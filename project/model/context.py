
class ContextTemplate:
    """
    Создает контекст для сессии, который включает в себя системный, пользовательский и ассистентский контексты.
    Контекст используется для хранения информации, которая может быть полезна в процессе взаимодействия с пользователем.
    """
    def __init__(self, session):
        self.session = session
        self.context_system = {}
        self.context_user = {}
        self.context_assistant = {}

    def set_context_system(self, context: str):
        self.context_system += context
        
    def set_context_user(self, context: str):
        self.context_user += context

    def set_context_assistant(self, context:str):
        self.context_assistant += context

    def get_context_system(self) -> str:
        return self.context_system
    
    def get_context_user(self) -> str:
        return self.context_user
    
    def get_context_assistant(self) -> str:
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