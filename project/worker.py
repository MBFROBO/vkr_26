import os, re, json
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


def parse_json(json_string: str) -> dict:
    # Исправляем кавычки
    try:
        s_fixed = (
            json_string.replace("{'", '{"')
            .replace("': '", '": "')
            .replace("', '", '", "')
            .replace("'}", '"}')
            .replace("\\n", "")
            .replace("\\", "")
        )

        data = json.loads(s_fixed)
        return data
    except json.JSONDecodeError:
        return "Ошибка: Неверный формат JSON."
    


def extract_questions_dict(text: str) -> dict:
    pattern = r"(\d+)\.\s*(.*?)(?=\d+\.|$)"
    matches = re.findall(pattern, text, re.DOTALL)
    return {
        f"question_{int(num)}": re.sub(r'["\n]+', " ", txt).strip()
        for num, txt in matches
    }


@celery.task(name="get_context", queue="AI_worker")
def get_context(session_id: str) -> dict:
    """
    Получаем контекст пользователя по session_id
    """
    model = session_object.get_session(session_id)
    if model is None:
        return {"type": "init", "content": "Сессия не найдена."}

    context = model.context_manager.get_context_user()
    return {"type": "context", "content": context}


@celery.task(name="create_task", queue="AI_worker")
def create_task():
    model = Model()
    session_id = session_object.create_session(model)
    return {"session_id": str(session_id)}


@celery.task(name="start_chat", queue="AI_worker")
def start_chat(session_id: str) -> dict:
    """
    Начало сессии чата с пользователем.
    """
    model = session_object.get_session(session_id)
    if model is None:
        return {"type": "init", "content": "Сессия не найдена."}
    message = model.init_message_generate()
    return {"type": "init", "content": message}


@celery.task(name="generate_followup_questions", queue="AI_worker")
def generate_followup_questions(
    session_id: str, prompt: str, embed_model_context: str
) -> dict:
    questions = session_object.get_session(session_id).pipeline(
        prompt, "leading_questions"
    )
    return extract_questions_dict(questions)


@celery.task(name="add_context", queue="AI_worker")
def add_context(
    session_id: str, correct: str, triggers: list, actions: list, modules: list
) -> dict:
    new_result = session_object.get_session(session_id).pipeline(
        correct, "add_context", triggers=triggers, actions=actions, modules=modules
    )
    return {"type": "add_context", "content": new_result}


@celery.task(name="generate_answer", queue="AI_worker")
def generate_answer(session_id: str, prompt: str) -> dict:
    answer = session_object.get_session(session_id).pipeline(
        prompt, "answer_leading_questios"
    )
    return {"type": "answer", "content": answer}


@celery.task(name="generate_result", queue="AI_worker")
def generate_result(session_id: str, triggers: list, actions: list) -> dict:
    reslut = session_object.get_session(session_id).pipeline(
        "Создай пайпалйн для Modula. СНАЧАЛА ВЫВЕДИ  JSON, затем $$$$ и ПОСЛЕ - ИНСТРУКЦИЮ\n",
        "result_message",
        triggers=triggers,
        actions=actions,
        embedding_doc_search=True,
    )
    _json, _instruction = reslut.split("$$$$")
    return {"type": "result", "content": parse_json(_json), "description": _instruction}


@celery.task(name="get_context_api", queue="AI_worker")
def get_context_api(session_id: str) -> dict:
    result = session_object.get_session(session_id).history()
    return {"type": "context", "content": result}


@celery.task(name="demo", queue="AI_worker")
def demo(prompt: str, context: str) -> dict:
    model = Model()
    answer = model.demo_answer(prompt, context)

    return {"type": "demo", "content": answer}
