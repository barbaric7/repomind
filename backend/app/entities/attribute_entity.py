from dataclasses import dataclass

from app.entities.base_entity import BaseEntity


@dataclass
class AttributeEntity(BaseEntity):
    """A class attribute, e.g. self.name inside a method or User.count."""

    name: str

    class_name: str | None

    file_path: str

    start_line: int

    end_line: int
