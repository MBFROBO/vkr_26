from fastapi import Body, FastAPI, Form, Request, Header
from typing import Annotated
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .session import session_object
from .worker import (
    create_task,
    start_chat,
    generate_answer,
    generate_summary,
    generate_followup_questions,
)
from celery.result import AsyncResult


app = FastAPI()
app.mount("/static", StaticFiles(directory="project/static"), name="static")
templates = Jinja2Templates(directory="project/templates")




@app.get("/")
async def home(request: Request):
    return templates.TemplateResponse("home.html", context={"request": request})


@app.get("/create_session", status_code=200)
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
    session_id = session_object.create_session(create_task.delay().result)
    return JSONResponse({"session_id": session_id})


@app.post("/chat/start/{session_id}", status_code=200)
async def func_start_chat(session_id: str, request: Request):
    """
    Начинаем чат с пользователем по его UUID сессии
    """
    task = start_chat.delay(session_id)
    return {"type":"task", "message": task.id}


@app.post("/chat/send/{session_id}", status_code=200)
async def func_chat(session_id: str, question: Annotated[str | None, Form()] = None):
    """
        Отправляем сообщение в чат с пользователем по его UUID сессии
    """
    return JSONResponse({"message": "Chat message sent"})


@app.delete("/delete_session", status_code=200)
async def delete_session(session_id: Annotated[str | None, Header()] = None):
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


@app.get("/tasks/{task_id}")
async def get_status(task_id):
    task_result = AsyncResult(task_id)
    if task_result.state == "PENDING":
        message = {"status": "pending", 
                   "task_id": task_id}
        
    elif task_result.state == "SUCCESS":
        message = {
            "status": "success",
            "task_id": task_id,
            "content": str(task_result.result["content"]),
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
