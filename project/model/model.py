import torch
from .connect import Connect_LLM
from .emb import Embedding
from .context import ContextManager
from transformers import AutoTokenizer


class Model(Connect_LLM, Embedding, ContextManager):
    """Класс для работы с моделью LLM для генерации ответов на вопросы по контексту."""

    def __init__(self, session_id: str = None):
        self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B")
        self.model_llm = Connect_LLM()

        emb = Embedding()
        self.chunks, self.embeddings = emb.chunks, emb.embeddings

        self.context_manager = ContextManager()
        self.session_id = session_id

    def model_init(self):
        """
        Инициализируем соединение с API LLM
        """

    def generate_answer_openai(self, question: str, context: str, max_tokens=150):
        prompt = f"Контекст:\n{context}\n\nВопрос: {question}\nОтвет:"

        try:
            response = self.model_llm.ChatCompletion.create(
                model=self.model_name,
                messages=[
                    self.context_manager.get_context_system(self.session_id),
                    self.context_manager.get_context_user(self.session_id),
                ],
                max_tokens=max_tokens,
                temperature=0.7,
                top_p=0.95,
                n=1,
                stop=None,
                presence_penalty=0.0,
                frequency_penalty=0.0,
            )
            answer = response.choices[0].message.content.strip()
            return answer
        except Exception as e:
            return f"[Ошибка]: {str(e)}"

    def generate_summary() -> dict:
        """ """
        pass

    def init_message_generate(self):
        """
        Инициализирует сообщение для генерации ответа.
        """
        return "Здравствуйте, какую задачу я могу решить для Вас?"

    def init_leading_questions(self):
        prompt = {
            "role": "system",
            "content": """Сформулируй 3 наводящих вопроса к пользователю, чтобы уточнить детали.
                Пример формата:
                1. В первом вопросе уточни вопрос о платформе, на которой нужно реализовать решения.
                2. Во втором вопросе уточни, какие данные нужно использовать для решения задачи.
                3. В третьем вопросе уточни, какие ограничения есть по времени или ресурсам для решения задачи.

                Выведи только вопросы, без лишнего текста.""",
        }

        return prompt

    def generate_answer(self, question: str, context: str, max_new_tokens=500) -> str:
        """
        Генерирует ответ на вопрос с использованием контекста.
        """
        return self.generate_answer_local(question, context, max_new_tokens)
