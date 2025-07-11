import os
import requests
from celery import Celery
from .model import Embedding


celery = Celery(__name__)
celery.conf.broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
celery.conf.result_backend = os.environ.get(
    "CELERY_RESULT_BACKEND", "redis://localhost:6379/1"
)

"""
    Модуль для создания эмбеддингов
"""

CREATE_EMBEDDING_PATH = "http://127.0.0.1:8005/embed"


@celery.task(task_name="create_embedding")
def create_embedding(texts: dict):
    response = requests.post(CREATE_EMBEDDING_PATH, data=texts)
    return response


@celery.task(task_name="get_embedding")
def get_embedding(text: str):
    return Embedding().to_embeddings(text)
