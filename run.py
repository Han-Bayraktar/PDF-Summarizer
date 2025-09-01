from app import create_app
import os

if __name__ == "__main__":
    app, celery = create_app()

    os.makedirs('uploads', exist_ok=True)
    os.makedirs('summaries', exist_ok=True)

    app.run(debug=True, host='0.0.0.0', port=5000)