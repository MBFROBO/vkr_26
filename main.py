import uvicorn
import fastapi
import pydantic

APP = fastapi.applications.FastAPI()


@APP.get("/")
async def index():
    return "Hello World"


uvicorn.run(app = APP, host = "127.0.0.1", port=8000)