
from openai import OpenAI
from .settings import MODEL_API_KEY, MODEL_URL

class Connect_LLM:
    """
    Класс для подключения к API LLM модели
    """
    def __init__(self):
        return self._connect()
    
    def _connect(self):
        """
        Метод для подключения к API модели.
        """
        try:
            client = OpenAI(
                base_url = MODEL_URL,
                api_key = MODEL_API_KEY,
            )
        except Exception as e:
            print(f"Ошибка подключения к модели: {e}")
            return None
        return client
    