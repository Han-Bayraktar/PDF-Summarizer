from flask import Blueprint, request, render_template, jsonify, send_file, current_app
from werkzeug.utils import secure_filename
import os
import uuid
from datetime import datetime
from .summarizer import summarize_pdf_task
from .celery_app import celery

main = Blueprint('main', __name__)

ALLOWED_EXTENSIONS = {'pdf'}


def allowed_file(filename):
    return '.' in filename and filename.rsplit('.', 1)[1].lower() in ALLOWED_EXTENSIONS


@main.route('/', methods=['GET', 'POST'])
def index():
    if request.method == 'GET':
        return render_template('index.html')

    try:
        if 'pdf' not in request.files:
            return jsonify({'success': False, 'error': 'Dosya seçilmedi'})

        file = request.files['pdf']
        if file.filename == '':
            return jsonify({'success': False, 'error': 'Dosya seçilmedi'})

        if file and allowed_file(file.filename):

            original_filename = secure_filename(file.filename)
            unique_filename = f"{uuid.uuid4()}_{original_filename}"

            upload_folder = current_app.config['UPLOAD_FOLDER']
            if not os.path.exists(upload_folder):
                os.makedirs(upload_folder, exist_ok=True)

            file_path = os.path.join(upload_folder, unique_filename)
            file.save(file_path)

            task = summarize_pdf_task.delay(file_path, original_filename)

            return jsonify({
                'success': True,
                'task_id': task.id,
                'message': 'Dosya yüklendi ve işlem başlatıldı'
            })

        else:
            return jsonify({'success': False, 'error': 'Geçersiz dosya formatı. Sadece PDF kabul edilir.'})

    except Exception as e:
        return jsonify({'success': False, 'error': f'Sunucu hatası: {str(e)}'})


@main.route('/status/<task_id>')
def task_status(task_id):
    try:
        task = celery.AsyncResult(task_id)

        if task.state == 'PENDING':
            response = {
                'state': task.state,
                'status': 'Görev bekleniyor...',
                'progress': 0
            }
        elif task.state == 'PROGRESS':
            response = {
                'state': task.state,
                'status': task.info.get('status', 'İşleniyor...'),
                'progress': task.info.get('progress', 0)
            }
        elif task.state == 'SUCCESS':
            response = {
                'state': task.state,
                'result': task.result
            }
        else:
            response = {
                'state': task.state,
                'error': str(task.info) if task.info else 'Bilinmeyen hata'
            }

        return jsonify(response)

    except Exception as e:
        return jsonify({
            'state': 'ERROR',
            'error': f'Durum kontrol hatası: {str(e)}'
        })


@main.route('/download/<filename>')
def download_file(filename):
    try:
        summary_folder = current_app.config['SUMMARY_FOLDER']
        file_path = os.path.join(summary_folder, filename)

        if not os.path.exists(file_path):
            return jsonify({'error': 'Dosya bulunamadı'}), 404

        return send_file(
            file_path,
            as_attachment=True,
            download_name=filename,
            mimetype='application/pdf'
        )

    except Exception as e:
        return jsonify({'error': f'Download hatası: {str(e)}'}), 500


@main.route('/api/health')
def health_check():
    try:
        i = celery.control.inspect()

        stats = i.stats()
        active_workers = len(stats) if stats else 0

        redis_connected = True
        try:
            from redis import Redis
            r = Redis(host='localhost', port=6379, db=0)
            r.ping()
        except:
            redis_connected = False

        return jsonify({
            'status': 'healthy',
            'redis_connected': redis_connected,
            'workers': active_workers,
            'timestamp': datetime.now().isoformat()
        })

    except Exception as e:
        return jsonify({
            'status': 'unhealthy',
            'message': str(e),
            'timestamp': datetime.now().isoformat()
        }), 500
