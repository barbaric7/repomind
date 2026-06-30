from dataclasses import dataclass

from app.entities.base_entity import BaseEntity


@dataclass
class ClassEntity(BaseEntity):

    name: str

    language: str

    file_path: str

    start_line: int

    end_line: int