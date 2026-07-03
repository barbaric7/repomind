from dataclasses import dataclass, field

from app.entities.base_entity import BaseEntity


@dataclass
class ClassEntity(BaseEntity):

    name: str

    language: str

    file_path: str

    start_line: int

    end_line: int

    bases: list[str] = field(default_factory=list)

    docstring: str | None = None

    is_enum: bool = False
