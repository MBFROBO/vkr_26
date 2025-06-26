from project.main import app
from fastapi.testclient import TestClient

import pytest


@pytest.fixture(scope="module")
def test_app():
    client = TestClient(app)
    yield client


"""
    Протестируем API для создания сессии и чата.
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


def test_create_session(test_app):
    response = test_app.get("/create_session")
    assert response.status_code == 200
    assert "session_id" in response.json()
    assert isinstance(response.json()["session_id"], str)


def test_create_chat(test_app):
    response = test_app.post("/create_chat", json={"session_id": "test_session"})
    assert response.status_code == 200
    assert "chat_id" in response.json()
    assert isinstance(response.json()["chat_id"], str)
