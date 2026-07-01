from dataclasses import dataclass

from app.entities.base_entity import BaseEntity


@dataclass
class ImportEntity(BaseEntity):

    module: str

    symbol: str | None

    alias: str | None

    is_relative: bool

    level: int

    file_path: str