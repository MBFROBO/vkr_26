from .main import get_engine
from .model import (
    Actions,
    Triggers,
    APIDocs,
    Connections,
    Modules
)
from .connect import BaseConnection
# from sqlalchemy import text
engine = get_engine()

conn_actions = BaseConnection(Actions, engine = engine)
conn_triggers = BaseConnection(Triggers, engine = engine)
conn_apidocs = BaseConnection(APIDocs, engine = engine)
conn_connections = BaseConnection(Connections, engine = engine)
conn_modules = BaseConnection(Modules, engine = engine)


class crud:

    @conn_actions.connect(validate=False)
    def update_actions(self, data):
        return data
    
    @conn_actions.connect(validate=False)
    def create_actions(self, data):
        return data
    
    @conn_actions.connect(validate=False)
    def delete_actions(self, data):
        return data
    
    @conn_actions.connect(validate=False)
    def read_actions(self, session_id: int | None = None):
        return None
    
    
    @conn_triggers.connect(validate=False)
    def update_triggers(self, data):
        return data
    
    @conn_triggers.connect(validate=False)
    def read_triggers(self):
        return None

    @conn_triggers.connect(validate=False)
    def delete_triggers(self, data):
        return data

    @conn_triggers.connect(validate=False)
    def create_triggers(self, data):
        return data
    

    @conn_apidocs.connect(validate=False)
    def read_apidocs(self):
        return None

    @conn_apidocs.connect(validate=False)
    def create_apidocs(self, data):
        return data
    
    @conn_apidocs.connect(validate=False)
    def delete_apidocs(self, data):
        return data

    @conn_apidocs.connect(validate=False)
    def update_apidocs(self, data):
        return data
    
    @conn_modules.connect(validate=False)
    def read_modules(self):
        return None

    @conn_modules.connect(validate=False)
    def create_modules(self, data):
        return data

    @conn_modules.connect(validate=False)
    def delete_modules(self, data):
        return data

    @conn_modules.connect(validate=False)
    def update_modules(self, data):
        return data
    

    @conn_connections.connect(validate=False)
    def read_connections(self):
        return None

    @conn_connections.connect(validate=False)
    def create_connections(self, data):
        return data

    @conn_connections.connect(validate=False)
    def delete_connections(self, data):
        return data

    @conn_connections.connect(validate=False)
    def update_connections(self, data):
        return data
    

    # Поиск по чанкам

    @conn_apidocs.connect(validate=False)
    def search_apidocs(self, embedding: list[float], k: int):
        """
            Функция векторного поиска по чанкам
            embedding: list[float] - вектор для поиска
            k: int - количество результатов
        """
        return [embedding, k]
    

crud_init = crud()