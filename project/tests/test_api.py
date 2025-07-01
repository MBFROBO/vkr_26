
from .conftest import create_session, test_app, enable_eager_tasks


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



def test_create_chat(test_app, create_session):
    session = create_session['session_id']
    print(f"Session ID: {session}")
    response = test_app.post(f"/chat/start/{session}")
    assert response.status_code == 200
    assert "type" in response.json()
    print(response.json())
    # assert isinstance(response.json()["chat_id"], str)
