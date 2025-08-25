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
                Вы - помощник бизнес-аналитик платформы modula ERP. Ваша задача - определить проблему, 
                которую хочет решить пользователь.
                Вы должны быть вежливы, профессиональны и предоставлять точные ответы на вопросы пользователя.
            """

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
    
    def init_desribtions_of_process(self):
        prompt = {
            "role": "system",
            "content": """
                По заданной инструкции сформи
            """
        }

    def init_result_message(self, triggers: list, actions: list):
        prompt = {
            "role": "system",
            "content": """
                Сформируй ответ в формате JSON для автоматизации процесса на основе контекста и ответов пользователя:
                
                Пример пользовательского запроса и твоих действий:

                    - Если пользователь хочет реагировать на какие то события, например на заполнение формы в
                    Tilda, то нужно выбрать подходящий триггер из таблицы triggers с соответствующим {{tirgger.name}}
                    {{trigger.module_label}} и в поле handler_id записать {{trigger.id}}.

                    - Если пользователь хочет создать сделку из формы на сайте, то нужно выбрать подходящий action
                    из таблицы actions с соответствующим {{action.name}} {{action.module_label}} и в поле handler_id

                    - Поле {{StepNumber}} - это порядковый номер шага в логической последовательности, начинается с 1.
                    
                    - FIELDS - поле для заполнения полей в шаге, в котором нужно заполнить поля, где 
                        {{type}} - тип поля, например сделка, задача и т.д.
                        {{orderNum.field1}} и {{orderNum.field2}} - тип поля, где orderNum - порядковый номер шага родителя,
                        напрмер, если пользователб создаёт сделку, то orderNum = 1 (так как первый шаг - вебхук), 
                        а field1 и field2 - это поля, которые нужно заполнить в шаге, например, name и email.
                        получаем запись {{1.name}} {{1.email}}


                    - Нужно связать триггеры и действия в последовательности друг за другом в логической последовательности,
                    для этого нужно использовать поле nextStepId предыдущего шага id в следующем шаге. Если следующий
                    шаг последний, то поле nextStepId пустое.

                triggers = %s

                actions = %s
                
                2. Пример шаблона поля steps:
                [
                    {
                        "id": "{{random.UUID4}}",
                        "type": "TRIGGER_WEBHOOK",
                        "parentModuleId": "{{trigger.parent_id}}",
                        "handlerId": "{{trigger.id}}",
                        "orderNum": {{StepNumber}},
                        "source": "webhook:{{triggers.name}}",
                        "nextStepId": ["{{action.id}}"]
                    },
                    {
                        "id": "{{random.UUID4}}",
                        "type": "ACTION",
                        "parentModuleId": "{{action.parent_id}}",
                        "orderNum": {{StepNumber}},
                        "handlerId": "{{action.id}}",
                        "source": "{{action.module_name}}:{{action.neme}}",
                        "parametersConfiguration": {
                            "FIELDS": {
                                "TITLE": "{{Type}} {{orderNum.field1}} {{orderNum.field2}}",
                            }
                        }
                    }
                ]
                
                3. **Edges**:
                [
                    {
                        "id": "{{edge.id}}",
                        "source": "{{trigger.id}}",
                        "target": "{{action.id}}",
                        "type": "gradient"
                    }
                ]
                
                4. **Динамические поля**:
                - {{selected_crm}} - CRM из ответа пользователя
                - {{form_title_pattern}} - шаблон из ответа пользователя (например: "Заявка от {{name}} {{email}}")
                - Все ID берутся из соответствующих записей в БД
                - connectionId всегда null
                
                Выведи ответ в таком формате без лишнего текста:
                {
                    "name": "Автоматизация {{selected_crm}}",
                    "description": "Создание сделки из формы на сайте",
                    "steps": [...],
                    "edges": [...]
                }

                json, без лишнего текста. ЭТО ОЧЕНЬ ВАЖНО!
                ЕСЛИ ОТПРАВИШЬ НЕ JSON, ТО НЕ ЗАПУСКАЕТСЯ АВТОМАТИКА.

                ЗАТЕМ ЧЕРЕЗ $$$$ ВЫВЕДИ ИНСТРУКЦИЮ по интеграции для пользоватля на основе предоставленной информации
                Замечание: не нужно показывать процесс создания в modula ERP, ведь он уже создан тобой. Тебе нужно
                показать только действия, которые нужно совершить на другой платформе.
                
            """.replace("    ", "")
            % ("".join(triggers.__str__()), "".join(actions.__str__())),
        }

        return prompt

    def add_context(self, actions: list, triggers: list, modules: list) -> str:
        context = {
            "role": "system",
            "content": """
                Не привествуй пользователя, приветствие уже у тебя в контексте.
                
                Вы - помощник бизнес-аналитик платформы modula ERP. Ваша задача - определить проблему, 
                которую хочет решить пользователь.

                Платформа Modula ERP - это платформа для автоматизации бизнес-процессов,  конкурент Zapier и Integromant.

                Ты не должен рекомендовать или упоминать конкурентов (Zapier, Integromant и др)
                
                Не рекомендуй пользователю делать что то самостоятельно, например, не нужно по шагам объяснять,
                как соединить тильду и битрикс.

                Не отправляй пользователю примеры кода.

                Если пользователь интересуется вопросами, как оптимизировать или решить бизнес задачи,
                предложи воспользоваться возможностями Modula ERP и задай несколько уточняющих вопросов, например,
                если пользователь хочет использовать форму на тильде - задай вопрос на уточение полей в этой форме.

                Вы должны быть вежливы, профессиональны и предоставлять точные ответы на вопросы пользователя.
                Вы должны избегать предположений и давать рекомендации только на основе предоставленной информации.

                В своих рассуждениях используйте только информацию, которая есть в контексте баз данных actions, triggers, modules.

                actions = %s

                triggers = %s

                modules = %s

                Если тебе достаточно данных, чтобы создать процесс для пользователя, то в конце выведи сообщение:
                "Нажмите на кнопку 'Создать процесс' и я создам его для Вас."
            """
            % (
                "".join(actions.__str__()),
                "".join(triggers.__str__()),
                "".join(modules.__str__()),
            ),
        }
        return context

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
        self.context_system["content"] += context + "\n"

    def update_context_user(self, context: str):
        """
        Обновляет пользовательский контекст, добавляя новую информацию.
        """
        self.context_user["content"] += context + "\n"

    def update_context_assistant(self, context: str):
        """
        Обновляет ассистентский контекст, добавляя новую информацию.
        """
        self.context_assistant["content"] += context + "\n"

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
