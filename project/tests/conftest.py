import pytest
from celery import shared_task

from project.main import app
from fastapi.testclient import TestClient


@pytest.fixture(scope="module")
def test_app():
    client = TestClient(app)
    yield client


@pytest.fixture(scope="module")
def create_session(test_app):
    response = test_app.get("/create_session")
    print(response.json())
    assert "session_id" in response.json()
    assert isinstance(response.json()["session_id"], str)

    return response.json()["session_id"]


@pytest.fixture(autouse=True)
def enable_eager_tasks(test_app):
    """Make sure tasks are executed eagerly in tests."""
    from project.worker import celery  

    celery.conf.update(task_always_eager=True, task_store_eager_result=True)
    yield
