from dataclasses import dataclass

from app.entities.base_entity import BaseEntity


@dataclass
class ImportEntity(BaseEntity):

    module: str

    alias: str | None

    file_path: str