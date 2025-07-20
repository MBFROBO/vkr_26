class ContextTemplate:
    """
    Создает контекст для сессии, который включает в себя системный, пользовательский и ассистентский контексты.
    Контекст используется для хранения информации, которая может быть полезна в процессе взаимодействия с пользователем.
    """

    def __init__(self, session):
        self.session = session
        self.context_system = self.__init_system_context()
        self.context_user = self.__init_user_context()
        self.context_assistant = self.__init_assistant_context()

    def __init_system_context(self):
        """
        Инициализирует системный контекст, который содержит инструкции для помощника.
        """
        context = {
            "role": "system",
            "content": """
                Вы - помощник бизнес-аналитик. Ваша задача - определить проблему, которую хочет решить пользователь.
                Вы должны быть вежливы, профессиональны и предоставлять точные ответы на вопросы пользователя.
                Вы должны избегать предположений и давать рекомендации только на основе предоставленной информации.
            """,
        }
        return context
    
    def init_leading_questions_answer(self):
        prompt = {
            "role": "system",
            "content": """
                Тебе поступили ответы на вопросы, которые ты задал пользователю. 
                Теперь покажи пользователю понимание задачи. Дай инструкции для выполнения его задач.
                Глубина инструкций: до api сериваса, с которыми пытается взаимодействовать пользователь.
            """,
        }
        return prompt
    
    def result_prompt(self) -> dict[str, any]:
        prompt = {
            "role": "system",
            "content": """
                Сформируй ответ в формате JSON для автоматизации процесса на основе данных из БД и ответов пользователя:
                
                Инструкции:
                1. **Выбор модулей**:
                - Триггер: Найди в module_trigger запись с type="WEBHOOK" и label="Получены данные из формы"
                - Действие: Найди в module_action запись с type="CREATE_DEAL" и crm="{{selected_crm}}"
                
                2. **Шаги**:
                [
                    {
                        "id": "{{trigger.id}}",
                        "type": "TRIGGER_WEBHOOK",
                        "parentModuleId": "{{trigger.parent_id}}",
                        "handlerId": "{{trigger.handler_id}}",
                        "source": "webhook:CUSTOM_WEBHOOK",
                        "nextStepId": ["{{action.id}}"]
                    },
                    {
                        "id": "{{action.id}}",
                        "type": "ACTION",
                        "parentModuleId": "{{action.parent_id}}",
                        "handlerId": "{{action.handler_id}}",
                        "source": "{{crm}}:create_deal",
                        "parametersConfiguration": {
                            "FIELDS": {
                                "TITLE": "{{form_title_pattern}}"
                            }
                        }
                    }
                ]
                
                3. **Edges**:
                [
                    {
                        "id": "{{edge.id}}",
                        "source": "{{action.id}}",
                        "target": "{{trigger.id}}",
                        "type": "gradient"
                    }
                ]
                
                4. **Динамические поля**:
                - {{selected_crm}} - CRM из ответа пользователя
                - {{form_title_pattern}} - шаблон из ответа пользователя (например: "Заявка от {{name}} {{email}}")
                - Все ID берутся из соответствующих записей в БД
                - connectionId всегда null
                
                Пример вывода:
                {
                    "name": "Автоматизация {{selected_crm}}",
                    "description": "Создание сделки из формы на сайте",
                    "steps": [...],
                    "edges": [...]
                }
            """.replace("    ", "")
        }
        return prompt
    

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

    def init_result_message(self):
        prompt = {
            "role": "system",
            "content": """По саммари сформируй пайплайн из сервисов и необходимых действий, которые нужно выполнить пользователю 
             выведи в формате 
             { 
                'steps' : []
             }
             { 
                'triggers' : []
             }
             {
                'actions' : []
             }

             выводи только в этом формате, не нужно лишних слов. внутри steps должна быть последовательность из api эндпоинтов, 
             внутри triggers - триггеры, если они есть
             внутри actions - последовательность действий, которые нужно выполнить
             """
        }

        return prompt
    
    def add_context(self):
        prompt = {
            "role": "system",
            "content": """
                Пользователь добавляет уточнение к контексту
                Используй его и создай новую последовательность инструкций для решения задачи
                пользователя.
            """
        }

        return prompt


    def __init_user_context(self):
        """
        Инициализирует пользовательский контекст, который содержит информацию о запросе пользователя.
        """
        context = {"role": "user", "content": ""}
        return context

    def __init_assistant_context(self):
        """
        Инициализирует ассистентский контекст, который содержит информацию о ответах помощника.
        """
        context = {"role": "assistant", "content": ""}
        return context
    

    def update_context_system(self, context: str):
        """
        Обновляет системный контекст, добавляя новую информацию.
        """
        self.context_system["content"] += (context + "\n")

    def update_context_user(self, context: str):
        """
        Обновляет пользовательский контекст, добавляя новую информацию.
        """
        self.context_user["content"] += (context + "\n")

    def update_context_assistant(self, context: str):
        """
        Обновляет ассистентский контекст, добавляя новую информацию.
        """
        self.context_assistant["content"] += (context + "\n")

    def get_context_system(self) -> dict:
        """
        Возвращает текущий системный контекст.
        """
        return self.context_system

    def get_context_user(self) -> dict:
        """
        Возвращает текущий пользовательский контекст.
        """
        return self.context_user

    def get_context_assistant(self) -> dict:
        """
        Возвращает текущий ассистентский контекст.
        """
        return self.context_assistant


class ContextManager:
    """
    Менеджер контекста, который управляет созданием и удалением контекстов для сессий.
    """

    def __init__(self):
        self.contexts = {}

    def create_context(self, session_id: str) -> ContextTemplate:
        context = ContextTemplate(session_id)
        self.contexts[session_id] = context
        return context

    def delete_context(self, session_id: str):
        if session_id in self.contexts:
            del self.contexts[session_id]

    def get_context(self, session_id: str) -> ContextTemplate:
        return self.contexts.get(session_id, None)

    # def get_context_system(self, session_id: str) -> dict:
    #     context = self.get_context(session_id)
    #     if context:
    #         return context.get_context_system()
    #     return None
    

    # def get_context_user(self, session_id: str) -> dict:
    #     context = self.get_context(session_id)
    #     if context:
    #         return context.get_context_user()
    #     return None
