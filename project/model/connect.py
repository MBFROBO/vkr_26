from openai import OpenAI
from huggingface_hub import InferenceClient
from .settings import MODEL_API_KEY, MODEL_URL, MODEL_EMBEDDINGS_KEY


class Connect_LLM:
    """
    Класс для подключения к API LLM модели
    """

    def __init__(self):
        pass

    def connect_embeddings(self):
        """
        Метод для подключения к API модели эмбеддингов.
        """
        try:
            client = InferenceClient(
                provider = "auto",
                api_key = MODEL_EMBEDDINGS_KEY,
            )
        except Exception as e:
            print(f"Ошибка подключения к модели эмбеддингов: {e}")
            return None
        return client

    def _connect(self):
        """
        Метод для подключения к API модели.
        """
        try:
            client = OpenAI(
                base_url = MODEL_URL,
                api_key=  MODEL_API_KEY,
            )
        except Exception as e:
            print(f"Ошибка подключения к модели: {e}")
            return None
        return client
