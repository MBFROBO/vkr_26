import os, re
from .model import Model
from .session import session_object
from celery import Celery


celery = Celery(__name__)
celery.conf.broker_url = os.environ.get("CELERY_BROKER_URL", "redis://localhost:6379/0")
celery.conf.result_backend = os.environ.get(
    "CELERY_RESULT_BACKEND", "redis://localhost:6379/1"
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

def extract_questions_dict(text: str) -> dict:
    pattern = r"(\d+)\.\s*(.*?)(?=\d+\.|$)"
    matches = re.findall(pattern, text, re.DOTALL)
    return {
        f"question_{int(num)}": re.sub(r'["\n]+', " ", txt).strip()
        for num, txt in matches
    }

@celery.task(name="create_task", queue = "AI_worker")
def create_task():
    model = Model()
    session_id = session_object.create_session(model)
    return {"session_id": str(session_id)}


@celery.task(name="start_chat", queue = "AI_worker")
def start_chat(session_id: str) -> dict:
    """
    Начало сессии чата с пользователем.
    """
    model = session_object.get_session(session_id)
    if model is None:
        return {"type": "init", "content": "Сессия не найдена."}
    message = model.init_message_generate()
    return {"type": "init", "content": message}


@celery.task(name="generate_followup_questions", queue = "AI_worker")
def generate_followup_questions(session_id: str, prompt: str) -> dict:
    questions = session_object.get_session(session_id).pipeline(prompt)
    return extract_questions_dict(questions)


@celery.task(name="generate_summary", queue = "AI_worker")
def generate_summary(session_id: str, summirize_prompt: str) -> dict:
    summary = session_object.get_session(session_id).pipeline(summirize_prompt)
    return {"type": "summary", "content": summary}


@celery.task(name="generate_answer", queue = "AI_worker")
def generate_answer(session_id: str, prompt: str) -> dict:
    answer = session_object.get_session(session_id).pipeline(prompt)
    return {"type": "answer", "content": answer}


@celery.task(name="generate_result", queue = "AI_worker")
def generate_result(session_id: str, result_prompt: str) -> dict:
    reslut = session_object.get_session(session_id).pipeline(result_prompt)
    return {"type": "summary", "content": reslut}


@celery.task(name="demo", queue = "AI_worker")
def demo(prompt: str, context: str) -> dict:
    model = Model()
    answer = model.demo_answer(prompt, context)
    
    return {"type": "demo", "content": answer}


    