from fastapi.testclient import TestClient
from project import app

session_id = None

test_app = TestClient(app)

def test_create_session(test_app):
    global session_id
    response = test_app.post("/create_session")
    assert response.status_code == 200
    assert "session_id" in response.json()
    session_id = response.json()["session_id"]


def test_delete_session(test_app):
    response = test_app.post("/delete_session", json={"session_id": session_id})
    assert response.status_code == 200
    assert "message" in response.json()
    assert response.json()["message"] == "Session deleted successfully"