import pydantic
from typing import Any, Mapping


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
    def repr_table(cls):
        return cls.__table_name__
