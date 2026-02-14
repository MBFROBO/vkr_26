import os
import requests
import pandas as pd
from celery import Celery
from celery.schedules import crontab

from .model import Embedding
from .database import (
    crud_init,
    Module_action,
    Module_triggers,
    Triggers,
    Actions,
    crud,
    model,
    Module_Modules
)
from .parcelib import scrape_documentation
from sqlalchemy import exc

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


@celery.task(task_name="embed_actions", queue="Embed_worker")
def embed_actions(prompt: dict[dict]):
    """
    Составляем эмбеддинговый контекст для actions
    """

    result_embedding = Embedding().to_embeddings(prompt["content"]["content"])
    crud_search = crud_init.search_actions(result_embedding, 5)

    df = pd.DataFrame(crud_search)
    df = df.loc[
        :,
        ["id", "description", "label", "module_name", "parentmoduleid"],
    ]
    return {"type": "chunk list", "content": df.to_dict(orient="records")}


@celery.task(task_name="embed_triggers", queue="Embed_worker")
def embed_triggers(prompt: dict[dict]):
    """
    Составляем эмбеддинговый контекст для triggers
    """

    result_embedding = Embedding().to_embeddings(prompt["content"]["content"])
    crud_search = crud_init.search_triggers(result_embedding, 5)

    df = pd.DataFrame(crud_search)
    df = df.loc[
        :,
        ["id", "description", "label", "module_label", "parentmoduleid"],
    ]
    return {"type": "chunk list", "content": df.to_dict(orient="records")}


@celery.task(task_name="parcelib", queue="Embed_worker")
def parse_documentation_page():
    """
    Функция для парсинга документации.
    Если в векторной базе нет данных, то парсим help. и сохраняем в базу.
    """
    modula_database = crud().read_module_configuration()
    for row in modula_database:
        row_data = model.Module_trigger_doc.repr_dataframe(row)
        vector_base_data = crud().read_modula_apidocs(module_id=row_data["id"])
        if len(vector_base_data) == 0 and row_data["link"] is not None:
            description = scrape_documentation(url=row_data["link"])
            embedding = Embedding().to_embeddings(description["content"])
            crud().create_modula_apidocs(
                (
                    str(row_data["id"]),
                    row_data["link"],
                    description["content"],
                    embedding,
                )
            )

    return "OK"

def modules_update():
    result = crud_init.read_module_modules()
    modules = [Module_Modules.repr_dataframe(vals) for vals in result]
    insetable_modules = [Module_Modules.sorted(_module) for _module in modules]

    def to_null(val):
        if val is None:
            return "Null"
        else:
            return val
        
    for module in insetable_modules:
        try:
            crud_init.create_modules(tuple(map(to_null, module)))
        except exc.IntegrityError:
            print("Данные уже есть в базе")

def triggers_updaete():
    result = crud_init.read_module_triggers()
    module_triggers = [Module_triggers.repr_dataframe(vals) for vals in result]

    for idx, trigger in enumerate(module_triggers):
        trigger["embedding"] = str(Embedding().to_embeddings(str(result[idx])))

    insertable_triggers = [Triggers.sorted(_action) for _action in module_triggers]

    def to_null(val):
        if val is None:
            return "Null"
        else:
            return val

    for trigger in insertable_triggers:
        try:
            crud_init.create_triggers(tuple(map(to_null, trigger)))
        except exc.IntegrityError:
            print("Данные уже есть в базе")


def actions_updaete():
    result = crud_init.read_module_action()
    module_actions = [Module_action.repr_dataframe(vals) for vals in result]

    for idx, action in enumerate(module_actions):
        action["embedding"] = str(Embedding().to_embeddings(str(result[idx])))

    insertable_actions = [Actions.sorted(_action) for _action in module_actions]

    def to_null(val):
        if val is None:
            return "Null"
        else:
            return val

    for action in insertable_actions:
        try:
            crud_init.create_actions(tuple(map(to_null, action)))
        except exc.IntegrityError:
            print("Данные уже есть в базе")


@celery.task(task_name="shedule_task", queue="Embed_worker")
def shedule_task():
    """
    Функция для актуализации данных в базе pgvector
    """
    triggers_updaete()
    actions_updaete()
    modules_update()

    return "OK"


celery.conf.beat_schedule = {
    "update_triggers_actions": {
        "task": "project.worker_embedding.shedule_task",
        "schedule": crontab(0, 0),
    },
    "parse_documentation": {
        "task": "project.worker_embedding.parse_documentation_page",
        "schedule": crontab(0, 1),
    },
}
