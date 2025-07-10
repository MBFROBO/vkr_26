import pydantic
from typing import Any, Mapping, Text


class Actions(pydantic.BaseModel):
    __table_name__ = "actions"
    id: str
    module_id: str
    name: str
    label: str
    description: str
    method: str
    endpoint: str
    parameters: str
    embedding: list

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls):
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"
    
class Modules(pydantic.BaseModel):
    __table_name__ = "modules"
    id: str
    name: str
    label: str
    description: str
    auth_type: str
    categories: str
    embedding: list

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls):
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"
    
class Connections(pydantic.BaseModel):
    __table_name__ = "connections"
    id: str
    trigger_id: str
    action_id: str
    mapping: str
    # created_at: str

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls):
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"

class Triggers(pydantic.BaseModel):
    __table_name__ = "triggers"
    id: str
    module_id: str
    name: str
    label: str
    description: str
    event_type: str
    payload_schema: str
    embedding: list

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls):
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"


class APIDocs(pydantic.BaseModel):
    __table_name__ = "api_docs"

    id: str
    module_id: str
    source_url: str
    content: Text
    embedding: list
    chunk_id: str

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls):
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"
