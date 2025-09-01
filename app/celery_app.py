from celery import Celery

def make_celery(app=None):
    if app is None:
        celery_app = Celery('summarizer')
        celery_app.config_from_object({
            'broker_url': 'redis://localhost:6379/0',
            'result_backend': 'redis://localhost:6379/0',
            'task_serializer': 'json',
            'accept_content': ['json'],
            'result_serializer': 'json',
            'timezone': 'UTC',
            'enable_utc': True,
            'task_track_started': True,
            'task_send_sent_event': True,
        })
    else:
        celery_app = Celery(
            app.import_name,
            broker=app.config.get('BROKER_URL', 'redis://localhost:6379/0'),
            backend=app.config.get('RESULT_BACKEND', 'redis://localhost:6379/0')
        )

        celery_app.conf.update({
            'task_serializer': 'json',
            'accept_content': ['json'],
            'result_serializer': 'json',
            'timezone': 'UTC',
            'enable_utc': True,
            'task_track_started': True,
            'task_send_sent_event': True,
        })

        celery_app.conf.update(app.config)

        class ContextTask(celery_app.Task):
            def __call__(self, *args, **kwargs):
                with app.app_context():
                    return self.run(*args, **kwargs)

        celery_app.Task = ContextTask

    return celery_app

celery = make_celery()