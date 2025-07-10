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
conn_Connections = BaseConnection(Connections, engine = engine)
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