

from fastapi import Body, FastAPI, Form, Request, Header
from typing import Annotated
from fastapi.responses import JSONResponse
from fastapi.staticfiles import StaticFiles
from fastapi.templating import Jinja2Templates
from .session import Session
from .worker import create_task


app = FastAPI()
app.mount("/static", StaticFiles(directory="project/static"), name="static")
templates = Jinja2Templates(directory="project/templates")

session_object = Session()


@app.get("/")
def home(request: Request):
    return templates.TemplateResponse("home.html", context={"request": request})


@app.get("/create_session", status_code = 200)
def create_session():
    """
    Создаём новую сессию и возвращаем её UUID

    Example:
    ```json
    {
        "session_id": "123e4567-e89b-12d3-a456-426614174000"
    }
    ```

    """
    return JSONResponse({"session_id": session_object.create_session()})


@app.delete("/delete_session", status_code = 200)
def delete_session(session_id: Annotated[str | None, Header()] = None):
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


@app.post("/tasks", status_code=201)
def run_task(payload=Body(...)):
    task_type = payload["type"]
    task = create_task.delay(int(task_type))
    return JSONResponse({"task_id": task.id})


@app.get("/tasks/{task_id}")
def get_status(task_id):
    return JSONResponse(task_id)
