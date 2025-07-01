from uuid import uuid4
from dataclasses import dataclass
from project.model import Model


@dataclass
class SessionData:
    session_id: str
    task: object

    @property
    def get_vals(self):
        return self.session_id, self.task


class Session:
    def __init__(self):
        self.__sessions: dict[str, object] = {}

    def create_session(self, model: object) -> str:
        _session = str(uuid4())
        k, v = SessionData(session_id=_session, task = model).get_vals
        self.__sessions[k] = v
        return _session
    
    def get_session(self, session: str) -> Model | None:
        """
        Получаем сессию по UUID.
        """
        return self.__sessions.get(session, None)

    def delete_session(self, session):
        self.__sessions.pop(session, None)

    def get_sessions_list(self) -> list:
        return list(self.__sessions.items())


session_object = Session()