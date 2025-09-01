from flask import Flask
from .celery_app import make_celery
import os

celery = None

def create_app():
    global celery

    app = Flask(__name__)
    app.config['SECRET_KEY'] = 'supersecretkey'
    app.config['BROKER_URL'] = 'redis://localhost:6379/0'
    app.config['RESULT_BACKEND'] = 'redis://localhost:6379/0'
    app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # 16MB max file size

    upload_folder = os.path.join(os.getcwd(), 'uploads')
    summary_folder = os.path.join(os.getcwd(), 'summaries')
    os.makedirs(upload_folder, exist_ok=True)
    os.makedirs(summary_folder, exist_ok=True)

    app.config['UPLOAD_FOLDER'] = upload_folder
    app.config['SUMMARY_FOLDER'] = summary_folder

    celery = make_celery(app)

    with app.app_context():
        from .routes import main
        app.register_blueprint(main)

    return app, celery