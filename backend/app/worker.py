import os

from celery import Celery

celery = Celery("agent", broker=os.getenv("REDIS_URL", "redis://localhost:6379/0"))
celery.conf.task_serializer = "json"
celery.conf.accept_content = ["json"]
