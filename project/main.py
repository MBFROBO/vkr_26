from fastapi import Body, FastAPI, Form, Request, Header
from typing import Annotated
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .session import Session
from .worker import (
    create_task,
    generate_answer,
    generate_summary,
    generate_followup_questions,
)


app = FastAPI()
app.mount("/static", StaticFiles(directory="project/static"), name="static")
templates = Jinja2Templates(directory="project/templates")

session_object = Session()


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
    session_id = session_object.create_session(create_task.delay())
    return JSONResponse({"session_id": session_id})


@app.get("/chat/start/{session_id}", status_code=200)
async def func_start_chat(session_id: str, request: Request):
    """
    Начинаем чат с пользователем по его UUID сессии
    """
    return start_chat.delay(session_id=session_id)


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
    return JSONResponse(task_id)
