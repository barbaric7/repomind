from dataclasses import dataclass

from app.entities.base_entity import BaseEntity


@dataclass
class RelationshipEntity(BaseEntity):

    source: str

    target: str

    relation: str