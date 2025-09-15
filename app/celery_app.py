# app/celery_app.py
from celery import Celery
from app.config import settings

celery_app = Celery(
    "code_review_worker",
    broker=settings.CELERY_BROKER_URL,
    backend=settings.CELERY_RESULT_BACKEND,
    include=["app.tasks"]
)

# Celery configuration
celery_app.conf.update(
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_track_started=True,
    task_time_limit=300,  # 5 minutes per task
    worker_max_tasks_per_child=100,
    worker_prefetch_multiplier=1,
)

# Rate limiting configuration
celery_app.conf.task_routes = {
    "app.tasks.analyze_pr_task": {"queue": "pr_analysis"},
}
celery_app.conf.task_annotations = {
    "app.tasks.analyze_pr_task": {"rate_limit": "10/m"}
}