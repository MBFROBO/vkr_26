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

@pytest.fixture(scope="module")
def create_session(test_app):

    response = test_app.get("/create_session")
    print(response.json())
    assert response.status_code == 200
    assert "session_id" in response.json()
    assert isinstance(response.json()["session_id"], str)

    return response.json()["session_id"]



def test_create_chat(test_app, create_session):

    response = test_app.post(f"/chat/start/{create_session}")
    assert response.status_code == 200
    assert "type" in response.json()
    print(response.json())
    # assert isinstance(response.json()["chat_id"], str)
