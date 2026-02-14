from typing import Literal
from .connect import Connect_LLM
from .context import ContextManager, ContextTemplate
from .emb import Embedding
from project.database import crud
from .settings import MODEL_NAME

import pandas as pd


class Model(Connect_LLM, ContextManager):
    """Класс для работы с моделью LLM для генерации ответов на вопросы по контексту."""

    def __init__(self, session_id: str = None):
        self.model_llm = Connect_LLM()._connect()
        self.model_name = MODEL_NAME

        self.context_manager: ContextTemplate = ContextManager().create_context(
            session_id
        )
        self.session_id = session_id

    def history(self):
        return ";".join(
            [
                ("user", self.context_manager.get_context_user()).__str__(),
                ("assistant", self.context_manager.get_context_assistant()).__str__(),
            ]
        )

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
                temperature=0.4,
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

    def pipeline(
        self,
        question: str,
        system_initial: Literal[
            "add_context",
            "leading_questions",
            "result_message",
            "default",
            "answer_leading_questios",
            None,
        ] = None,
        embedded_context: str | None = None,
        embedding_doc_search: bool = False,
        triggers: list | None = None,
        actions: list | None = None,
        modules: list | None = None,
    ) -> str:
        """
        Основной метод для генерации ответа на вопрос с использованием контекста.
        """

        if embedded_context:
            context = (
                self.context_manager.get_context_user()["content"] + embedded_context
            )
            self.context_manager.update_context_user(context)
        
        if embedding_doc_search:
            vector_context = Embedding().to_embeddings(self.context_manager.get_context_user()["content"])
            crud_search = crud().search_modula_apidocs(vector_context, 3)
            df = pd.DataFrame(crud_search)
            df = df.loc[
                    :,
                    ["description"],
                ]
            doc = df.to_dict(orient="records")
            question = "Инструкции: " + "; ".join(doc.__str__()) + "\n" + question

        match system_initial:
            case "add_context":
                sys_prompt = self.context_manager.add_context(
                    triggers=triggers, actions=actions, modules=modules
                )
            case "leading_questions":
                sys_prompt = self.context_manager.init_leading_questions()
            case "result_message":
                sys_prompt = self.context_manager.init_result_message(
                    triggers=triggers, actions=actions
                )
            case "answer_leading_questios":
                sys_prompt = {"content": None}
            case None:
                sys_prompt = {"content": None}

        try:
            prompt = self.context_manager.get_context_user()["content"] + question
            self.context_manager.update_context_user(prompt)
        except KeyError:
            raise KeyError(
                "Контекст пользователя не найден. Убедитесь, что сессия и контекст инициализированы."
            )
        return self.generate_answer_openai(prompt, sys_prompt)

    def generate_answer_openai(self, prompt: dict, system: dict) -> str:
        try:
            response = self.model_llm.chat.completions.create(
                model=self.model_name,
                messages=[
                    {
                        "role": "assistant",
                        "content": self.context_manager.get_context_assistant()[
                            "content"
                        ],
                    },
                    {
                        "role": "system",
                        "content": system.get("content"),
                    },
                    {"role": "user", "content": prompt},
                ],
                temperature=0.3,
            )
            answer = response.choices[0].message.content.strip()

            self.context_manager.update_context_assistant(answer)

            return answer
        except Exception as e:
            raise e

    def init_message_generate(self):
        """
        Инициализирует сообщение для генерации ответа.
        """
        return "Здравствуйте, какую задачу я могу решить для Вас?"
