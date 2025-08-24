import pydantic
from uuid import UUID
from typing import Any, Mapping, Text, Optional


class BaseMethods(pydantic.BaseModel):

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
    
    @classmethod
    def repr_table_name(cls):
        return cls.__table_name__

    @classmethod
    def repr_col_names(cls) -> str:
        return f"({', '.join(cls.model_fields.keys())})"
    
    @classmethod
    def repr_dataframe(cls, data) -> dict:
        return {
            k: v for k, v in zip(cls.model_fields.keys(), data)
        }
    
    @classmethod
    def prepare_to_insert(cls, data: Mapping[str, Any]) -> tuple:
        return tuple(data.values())
    
    @classmethod
    def serialize_embedding(cls, embedding):
        # Превращаем [0.1, -0.2, 0.3] → '{0.1,-0.2,0.3}'
        values = ",".join(map(str, embedding))
        return f"{{{values}}}"

    
class MululeApiDocs(BaseMethods):
    __table_name__ = "api_docs_modula"

    module_id: str | UUID
    link: str
    description: str
    embedding: str

    @classmethod
    def get_id_key(cls):
        return "module_id"
    

class Actions(BaseMethods):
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
    parentmoduleid: str

    
    @classmethod
    def get_id_key(cls):
        return "id"
    

    
class Modules(BaseMethods):
    __table_name__ = "modules"
    id: str
    auth_type: Optional[str]
    author_id: str
    description: str
    icon_path: str
    is_public: str
    label: str
    name: str
    rest_api_base: Optional[str]
    theme: str
    webhook_base_url: Optional[str]
    provider_id: Optional[str]

    @classmethod
    def get_id_key(cls):
        return "id"
    
class Connections(BaseMethods):
    __table_name__ = "connections"
    id: str
    trigger_id: str
    action_id: str
    mapping: str
    # created_at: str
    
    @classmethod
    def get_id_key(cls):
        return "id"

class Triggers(BaseMethods):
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
    parentmoduleid: str

    
    @classmethod
    def get_id_key(cls):
        return "id"



class APIDocs(BaseMethods):
    __table_name__ = "api_docs"

    id: str
    module_id: str
    source_url: str
    content: Text
    embedding: list
    chunk_id: str

    @classmethod
    def get_id_key(cls):
        return "id"


class Module_action(BaseMethods):
    __table_name__ = "module_action_view"

    id: str
    category: str
    description: str
    endpoint_url: str
    label: str
    method_type: str
    name: str
    module_description: str
    parentmoduleid: str
    module_label: str
    module_name: str
    
    @classmethod
    def get_id_key(cls):
        return "id"

   


class Module_triggers(BaseMethods):
    __table_name__ = "modulea_trigger_view"
    id: str
    category: str
    description: str
    label: str
    name: str
    module_description: str
    parentmoduleid: str
    module_label: str
    module_name: str

    @classmethod
    def get_id_key(cls):
        return "id"


class Module_trigger_doc(BaseMethods):
    __table_name__ = "module_trigger_doc"
    id: str | UUID
    category: str
    description: str
    link: str
    handler_type: str
    label: str
    name: str
    type: str

    @classmethod
    def get_id_key(cls):
        return "id"