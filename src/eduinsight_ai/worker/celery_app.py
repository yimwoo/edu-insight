from __future__ import annotations

from celery import Celery

from eduinsight_ai.config.settings import get_settings

settings = get_settings()

celery_app = Celery(
    "eduinsight_ai",
    broker=settings.celery_broker_url,
    backend=settings.celery_result_backend,
    include=["eduinsight_ai.tasks.pipeline"],
)

celery_app.conf.update(
    task_default_queue="eduinsight.default",
    task_serializer="json",
    result_serializer="json",
    accept_content=["json"],
    timezone="UTC",
    enable_utc=True,
    task_always_eager=settings.celery_task_always_eager,
)

