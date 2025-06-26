import os
from .model import Model
from .session import session_object
from celery import Celery



celery = Celery(__name__)
celery.conf.broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379")
celery.conf.result_backend = os.environ.get(
    "CELERY_RESULT_BACKEND", "redis://localhost:6379"
)

"""
Модуль для работы с Celery и задачами, связанными с моделью.

Пайплайн:
    1. Создание сессии
    2. Создание чата и получение приветственного сообщения
    3. Отправка сообщения в чат
    4. Получение наводящих вопросов
    5. Ответ на наводящие вопросы
    6. Получение саммари от асситента
    7. Подтверждение от пользователя
    8. Получение ответа от ассистента
"""


@celery.task(name="create_task")
def create_task():
    model = Model()
    return model


@celery.task(name="start_chat")
def start_chat(session_id: str) -> dict:
    """
    Начало сессии чата с пользователем.
    """
    model = session_object.get_session(session_id)
    if model is None:
        return {"type": "init", "content": "Сессия не найдена."}
    message = model.init_message_generate()
    return {"type": "init", "content": message}


@celery.task(name="generate_followup_questions")
def generate_followup_questions(model: Model, prompt: str) -> dict:
    questions: str = model(prompt)
    return {
        "type": "leading_questions",
        "content": {f"question_{k}": v for k, v in enumerate(questions.split("\n"))},
    }


@celery.task(name="generate_summary")
def generate_summary(model: Model) -> dict:
    summary = model.init_message_generate()
    return {"type": "summary", "content": summary}


@celery.task(name="generate_answer")
def generate_answer(model: Model, question: str, context: str) -> dict:
    answer = model.generate_answer(question, context)
    return {"type": "answer", "content": answer}
