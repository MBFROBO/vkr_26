from .main import get_engine, get_enginge_modula
from .model import (
    Actions,
    Triggers,
    APIDocs,
    Connections,
    Modules,
    Module_triggers,
    Module_action,
    MululeApiDocs,
    Module_trigger_doc,
    Module_Modules
)
from .connect import BaseConnection

engine = get_engine()
engine_modula = get_enginge_modula()

conn_actions = BaseConnection(Actions, engine = engine)
conn_triggers = BaseConnection(Triggers, engine = engine)
conn_apidocs = BaseConnection(APIDocs, engine = engine)
conn_connections = BaseConnection(Connections, engine = engine)
conn_modules = BaseConnection(Modules, engine = engine)
conn_modula_apidocs = BaseConnection(MululeApiDocs, engine=engine)

conn_module_action = BaseConnection(Module_action, engine=engine_modula)
conn_module_trigger = BaseConnection(Module_triggers, engine=engine_modula)
conn_module_configuration = BaseConnection(Module_trigger_doc, engine=engine_modula)
conn_module_modules = BaseConnection(Module_Modules, engine=engine_modula)


class crud:

    @conn_module_modules.connect(validate=False)
    def read_module_modules(self, module_id: str | None = None):
        """
        Docstring for read_module_modules

        Читаем данные из таблицы module БД modula
        
        :param self: Description
        :param module_id: Description
        :type module_id: str | None
        """
        return None

    @conn_module_configuration.connect(validate=False)
    def read_module_configuration(self, id: str | None = None):
        return None
    
    @conn_module_configuration.connect(validate=False)
    def create_module_configuration(self, data):
        return data
    
    @conn_module_configuration.connect(validate=False)
    def delete_module_configuration(self, data):
        return data
    
    @conn_module_configuration.connect(validate=False)
    def update_module_configuration(self, data):
        return data

    @conn_modula_apidocs.connect(validate=False)
    def read_modula_apidocs(self, module_id: str | None = None):
        return None

    @conn_modula_apidocs.connect(validate=False)
    def create_modula_apidocs(self, data):
        return data
    
    @conn_modula_apidocs.connect(validate=False)
    def delete_modula_apidocs(self, data):
        return data

    @conn_modula_apidocs.connect(validate=False)
    def update_modula_apidocs(self, data):
        return data
    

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
    
    @conn_module_trigger.connect(validate=False)
    def read_module_triggers(self):
        return None
    
    @conn_module_action.connect(validate=False)
    def read_module_action(self):
        return None

    # Поиск по чанкам

    @conn_apidocs.connect(validate=False)
    def search_apidocs(self, embedding: list[float], k: int):
        """
            Функция векторного поиска по чанкам
            embedding: list[float] - вектор для поиска
            k: int - количество результатов
        """
        return [embedding, k]
    
    @conn_actions.connect(validate=False)
    def search_actions(self, embedding: list[float], k: int):
        """
            Функция векторного поиска по чанкам
            embedding: list[float] - вектор для поиска
            k: int - количество результатов
        """
        return [embedding, k]
    
    @conn_triggers.connect(validate=False)
    def search_triggers(self, embedding: list[float], k: int):
        """
            Функция векторного поиска по чанкам
            embedding: list[float] - вектор для поиска
            k: int - количество результатов
        """
        return [embedding, k]
    
    @conn_modula_apidocs.connect(validate=False)
    def search_modula_apidocs(self, embedding: list[float], k: int):
        return [embedding, k]
    

crud_init = crud()