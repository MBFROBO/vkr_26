import asyncio

from fastapi import Body, FastAPI, Form, Request, Header
from typing import Annotated
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .database import crud, main
from .session import session_object
from .worker_embedding import shedule_task, parse_documentation_page
from .worker import (
    create_task,
    start_chat,
    generate_answer,
    add_context,
    generate_followup_questions,
    generate_result,
    celery,
    demo,
    get_context,
    get_context_api,
)

from .worker_embedding import (
    create_embedding,
    embed_context,
    embed_actions,
    embed_triggers,
)
from .datastruct import Texts
from sqlalchemy import text

app = FastAPI()
app.mount("/static", StaticFiles(directory="project/static"), name="static")
templates = Jinja2Templates(directory="project/templates")


async def wait_for_result(task_id: str, timeout: int = 30, poll_interval: int = 1):
    """
    Ожидаем завершения задачи Celery с таймаутом и периодическим опросом.
    Если задача не завершена в течение таймаута, выбрасываем исключение TimeoutError
    """
    result = celery.AsyncResult(task_id)

    elapsed = 0
    while not result.ready():
        await asyncio.sleep(poll_interval)
        elapsed += poll_interval
        if elapsed >= timeout:
            raise TimeoutError("Задача не завершена за отведённое время")

    if result.failed():
        raise Exception(f"Ошибка выполнения задачи: {result.result}")

    return result.result


@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("home.html", context={"request": request})


@app.post("/chat/demo", status_code=200, tags=["Demo"])
async def demo_chat(prompt: Texts = Form(...)):
    """
    Демоентрационный чат
    """
    embed_context_ravel = None
    embeddings_id = embed_context.delay(prompt.text).id

    try:
        embed_context_ravel = await wait_for_result(embeddings_id, poll_interval=1)
    except TimeoutError as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

    task_id = demo.delay(prompt.text, embed_context_ravel["content"]).id

    return {"type": "task", "id": task_id}


@app.get("/chat/history/{session_id}", status_code=200, tags=["History"])
async def get_history(session_id: str):
    task_id = get_context_api.delay(session_id).id
    try:
        result = await wait_for_result(task_id, poll_interval=1)
    except TimeoutError as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    return JSONResponse({"history": result})


@app.post("/create_session", status_code=200, tags=["Main pipeline"])
async def create_session():
    """
    Создаём новую сессию и возвращаем её UUID

    Example:
    ```json
    {
        "session_id": "123e4567-e89b-12d3-a456-426614174000"
    }
    ```
    """
    task_id = create_task.delay().id
    try:
        result = await wait_for_result(task_id, poll_interval=1)
    except TimeoutError as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    return JSONResponse(result)


@app.post("/chat/start/{session_id}", status_code=200, tags=["Main pipeline"])
async def func_start_chat(session_id: str, request: Request):
    """
    Начинаем чат с пользователем по его UUID сессии
    """
    task_id = start_chat.delay(session_id).id
    try:
        result = await wait_for_result(task_id)
    except TimeoutError as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

    return {"type": "task", "message": result}


@app.post("/chat/leading_questions/{session_id}", status_code=200, tags=["Sub"])
async def func_leading_questions(
    session_id: str, prompt: Annotated[str | None, Form()] = None
):
    """
    Генерируем наводящие вопросы для пользователя по его UUID сессии
    """

    embed_context_ravel = None
    embeddings_id = embed_context.delay(prompt).id

    try:
        embed_context_ravel = await wait_for_result(embeddings_id, poll_interval=1)
    except TimeoutError as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

    task_id = generate_followup_questions.delay(
        session_id, prompt, embed_context_ravel.get("content")
    ).id

    return {"type": "task", "id": task_id}


@app.post("/chat/send/{session_id}", status_code=200, tags=["Main pipeline"])
async def func_chat(session_id: str, question: Annotated[str | None, Form()] = None):
    """
        Отправляем сообщение в чат с пользователем по его UUID сессии
    """

    actions = "".join(crud().read_actions().__str__())
    triggers = "".join(crud().read_triggers().__str__())
    modules = "".join(crud().read_modules().__str__())

    task_id = add_context.delay(session_id, question, triggers, actions, modules).id
    return {"type": "task", "id": task_id}


@app.post("/chat/answers_for_questions/{session_id}", status_code=200, tags=["Sub"])
async def answ_for_questions(
    session_id: str,
    answer_1: Annotated[str | None, Form()] = None,
    answer_2: Annotated[str | None, Form()] = None,
    answer_3: Annotated[str | None, Form()] = None,
):
    """
    Отправляем ответ на наводящие вопросы по UUID сессии
    """
    answers = f"""
    1. {answer_1}
    2. {answer_2}
    3. {answer_3}
    """
    task_id = generate_answer.delay(session_id, answers).id

    return {"type": "task", "id": task_id}


@app.post("/chat/add_context/{session_id}", status_code=200, tags=["Sub"])
async def add_context_task(
    session_id: str, correction: Annotated[str | None, Form()] = None
):
    """Генерируем саммари по UUID сессии"""

    actions = "".join(crud().read_actions().__str__())
    triggers = "".join(crud().read_triggers().__str__())
    modules = "".join(crud().read_modules().__str__())

    task_id = add_context.delay(session_id, correction, triggers, actions, modules).id
    return {"type": "task", "id": task_id}


@app.post("/chat/result/{session_id}", status_code=200, tags=["Main pipeline"])
async def generate_result_message(session_id: str):
    """
    Генерируем ответ ассистента по UUID сессии
    """
    current_context = await wait_for_result(
        get_context.delay(session_id).id, poll_interval=1
    )

    actions = embed_actions.delay(current_context).id
    triggers = embed_triggers.delay(current_context).id

    try:
        _actions = await wait_for_result(actions, poll_interval=1)
        _triggers = await wait_for_result(triggers, poll_interval=1)
    except TimeoutError as e:
        return JSONResponse({"error": str(e)}, status_code=500)
    except Exception as e:
        return JSONResponse({"error": str(e)}, status_code=500)

    task_id = generate_result.delay(
        session_id, actions=_actions["content"], triggers=_triggers["content"]
    ).id

    return {"type": "task", "id": task_id}


@app.delete("/delete_session/{session_id}", status_code=200, tags=["Main pipeline"])
async def delete_session(session_id: str):
    """
    Завершаем сессию по её UUID
    Example:
    ```json
    {
        "message": "Session deleted successfully"
    }
    ```
    """
    session_object.delete_session(session_id)
    return JSONResponse({"message": "Session deleted successfully"})


@app.post("/create_embedding", status_code=200,  tags=["Embedding"])
async def create_embedding_main(texts: Texts):
    """
    Создаём эмбеддинги текстов
    """
    print(texts.text)
    task_id = create_embedding(texts).id

    return {"type": "task", "id": task_id}


@app.get("/tasks/{task_id}", tags=["Main pipeline"])
async def get_status(task_id):
    task_result = celery.AsyncResult(task_id)

    if task_result.state == "PENDING":
        message = {"status": "pending", "task_id": task_id}

    elif task_result.state == "SUCCESS":
        message = {
            "status": "success",
            "task_id": task_id,
            "content": str(task_result.result),
        }
    elif task_result.state == "FAILURE":
        message = {
            "status": "failure",
            "task_id": task_id,
            "error": str(task_result.result),
        }
    else:
        message = {
            "status": "unknown",
            "task_id": task_id,
            "result": str(task_result.result),
        }

    return JSONResponse(message)


@app.get("/tasks/test/test_syncer", tags=["test"])
async def startup_event():
    shedule_task.delay()
    parse_documentation_page.delay()


@app.get("/test/db/connection/modula", tags=["test"])
def test_db_connection():
    engine = main.get_enginge_modula()
    if engine:
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                return True
        except Exception as e:
            print(f"DB connection failed: {e}")
            return False

    else: 
        return "Error"

@app.get("/test/db/connection/ai",  tags=["test"])
def test_db_ai_connection():
    engine = main.get_engine()
    if engine:
        try:
            with engine.connect() as conn:
                conn.execute(text("SELECT 1"))
                return True
        except Exception as e:
            print(f"DB connection failed: {e}")
            return False