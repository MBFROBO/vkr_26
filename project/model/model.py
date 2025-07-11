from .connect import Connect_LLM
# from .emb import Embedding
from .context import ContextManager, ContextTemplate
from .settings import MODEL_NAME
# from transformers import AutoTokenizer


class Model(Connect_LLM, ContextManager):
    """Класс для работы с моделью LLM для генерации ответов на вопросы по контексту."""

    def __init__(self, session_id: str = None):
        # self.tokenizer = AutoTokenizer.from_pretrained("Qwen/Qwen3-8B")
        self.model_llm = Connect_LLM()._connect()
        self.model_name = MODEL_NAME

        # emb = Embedding()
        # self.chunks, self.embeddings = emb.chunks, emb.embeddings

        self.context_manager: ContextTemplate = ContextManager().create_context(
            session_id
        )
        self.session_id = session_id

    def demo_answer(self, prompt, context: str):
        """
            Демонстрационный ответ на запрос (с контекстом)
        """
        try:
            response = self.model_llm.chat.completions.create(
                model=self.model_name,
                messages=[

                    {
                        "role": "system",
                        "content": f"""
                            Отвечай в только а приведённом ниже контексте
                            если контекст пустой, то ответь: К сожалению, я не могу ответить на этот вопрос.
                            если в контексте есть схожая информция, собери ответ

                            Контекст: {context}
                        """,
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
            )
            answer = response.choices[0].message.content.strip()

            return answer
        except Exception as e:
            raise e

    def model_init(self):
        """
        Инициализируем соединение с API LLM
        """
        pass

    def pipeline(self, question: str) -> str:
        """
        Основной метод для генерации ответа на вопрос с использованием контекста.
        """
        try:
            prompt = self.context_manager.get_context_user()["content"] + question
        except KeyError:
            raise KeyError(
                "Контекст пользователя не найден. Убедитесь, что сессия и контекст инициализированы."
            )
        return self.generate_answer_openai(prompt)


    def generate_answer_openai(self, prompt: dict):
        try:
            response = self.model_llm.chat.completions.create(
                model=self.model_name,
                messages=[
                    # self.context_manager.get_context_system(),
                    # prompt,
                    {
                        "role": "system",
                        "content": self.context_manager.get_context_system()["content"],
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.7,
            )
            answer = response.choices[0].message.content.strip()

            self.context_manager.update_context_system(prompt)
            self.context_manager.update_context_system(answer)

            return answer
        except Exception as e:
            raise e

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
