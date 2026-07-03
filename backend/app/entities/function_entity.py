from dataclasses import dataclass, field

from app.entities.base_entity import BaseEntity


@dataclass
class FunctionEntity(BaseEntity):

    name: str

    language: str

    file_path: str

    start_line: int

    end_line: int

    parameters: list[str] = field(default_factory=list)

    class_name: str | None = None

    return_type: str | None = None

    docstring: str | None = None

    is_async: bool = False
