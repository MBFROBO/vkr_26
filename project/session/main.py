from uuid import uuid4

class Session:
    def __init__(self):
        self.__sessions: list[str] = []
        self.__tasks: list[str] = []

    def create_session(self):
        _session = str(uuid4())
        self.__sessions.append(_session)
        return _session

    def delete_session(self, session):
        self.__sessions = list(set(self.__sessions) - set([session]))

    def get_sessions_list(self) -> list:
        return self.__sessions
    
    def add_task(self, task_id: str):
        self.__tasks.append(task_id)
    
    def get_tasks_list(self) -> list:
        return self.__tasks
    
    
    

