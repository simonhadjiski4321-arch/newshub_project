from celery import Celery

app = Celery("newshub_project")
app.config_from_object("django.conf:settings", namespace="CELERY")
app.autodiscover_tasks()
