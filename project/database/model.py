import pydantic
from typing import Any, Mapping, Text


class Actions(pydantic.BaseModel):
    __table_name__ = "actions"

    id: str
    embedding: list
    category: str
    description: str
    endpoint_url: str
    label: str
    method_type: str
    name: str
    module_description: str
    module_label: str
    module_name: str

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls) -> str:
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"
    
    @classmethod
    def sorted(cls, data: Mapping[str, Any]) -> list:
        """
            Функция сортировки словаря по ключам в порядке следования в классе.
        """
        ordered_list = []
        
        for field in cls.model_fields.keys():
            value = data.get(field)
            ordered_list.append(value)

        return ordered_list

    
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
    embedding: list
    category: str
    description: str
    label: str
    name: str
    module_description: str
    module_label: str
    module_name: str
    

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls):
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"
    
    @classmethod
    def sorted(cls, data: Mapping[str, Any]) -> list:
        """
            Функция сортировки словаря по ключам в порядке следования в классе.
        """
        ordered_list = []
        
        for field in cls.model_fields.keys():
            value = data.get(field, "")
            ordered_list.append(value)

        return ordered_list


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


class Module_action(pydantic.BaseModel):
    __table_name__ = "module_action_view"

    id: str
    category: str
    description: str
    endpoint_url: str
    label: str
    method_type: str
    name: str
    module_description: str
    module_label: str
    module_name: str

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls):
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"
    
    @classmethod
    def repr_dataframe(cls, data) -> dict:
        return {
            k: v for k, v in zip(cls.model_fields.keys(), data)
        }
    
   


class Module_triggers(pydantic.BaseModel):
    __table_name__ = "modulea_trigger_view"
    id: str
    category: str
    description: str
    label: str
    name: str
    module_description: str
    module_label: str
    module_name: str

    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls):
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def get_id_key(cls):
        return "id"
    
    @classmethod
    def repr_dataframe(cls, data) -> dict:
        return {
            k: v for k, v in zip(cls.model_fields.keys(), data)
        }
    
    @classmethod
    def prepare_to_insert(cls, data: Mapping[str, Any]) -> tuple:
        return tuple(data.values())
    
    