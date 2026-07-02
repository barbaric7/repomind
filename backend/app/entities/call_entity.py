from dataclasses import dataclass

from app.entities.base_entity import BaseEntity


@dataclass
class CallEntity(BaseEntity):

    caller: str

    callee: str

    file_path: str