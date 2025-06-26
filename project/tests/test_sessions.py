from fastapi.testclient import TestClient
from project.main import app
import pytest
# from ..main import app

session_id = None


@pytest.fixture(scope="module")
def test_app():
    client = TestClient(app)
    yield client  # testing happens here


def test_create_session(test_app):
    global session_id
    response = test_app.get("/create_session")
    assert response.status_code == 200
    assert "session_id" in response.json()
    session_id = response.json()["session_id"]


def test_delete_session(test_app):
    global session_id
    print(session_id)
    response = test_app.delete("/delete_session", headers={"session_id": session_id})
    assert response.status_code == 200
    assert "message" in response.json()
    assert response.json()["message"] == "Session deleted successfully"
