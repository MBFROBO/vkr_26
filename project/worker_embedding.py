import os
import requests
import time
import pandas as pd
from celery import Celery
from celery.schedules import crontab

from .model import Embedding
from .database import crud_init


celery = Celery(__name__)
celery.conf.broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
celery.conf.result_backend = os.environ.get(
    "CELERY_RESULT_BACKEND", "redis://localhost:6379/1"
)

"""
    Модуль для создания эмбеддингов
"""

CREATE_EMBEDDING_PATH = "http://127.0.0.1:8005/embed"


@celery.task(task_name="create_embedding", queue="Embed_worker")
def create_embedding(texts: dict):
    response = requests.post(CREATE_EMBEDDING_PATH, data=texts)
    return response


@celery.task(task_name="demo", queue="Embed_worker")
def embed_context(prompt: str):
    """
    Составляем эмбеддинговый контекст
    """
    result_embedding = Embedding().to_embeddings(prompt)
    crud_search = crud_init.search_apidocs(result_embedding, 3)

    df = pd.DataFrame(crud_search)
    return {"type": "chunk list", "content": str(df["content"].ravel().tolist())}


@celery.task(task_name="shedule_task", queue="Embed_worker")
def shedule_task():
    module_actions_data = crud_init.read_module_action()
    module_triggers_data = crud_init.read_module_triggers()

    return {"actions":module_actions_data.__str__(), "triggers":module_triggers_data.__str__()}

celery.conf.beat_schedule = {
    'task-every-10-seconds': {
        'task': 'project.worker_embedding.shedule_task',
        'schedule': 30.0,  
    },
}