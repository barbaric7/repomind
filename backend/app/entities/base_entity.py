from dataclasses import dataclass
from uuid import uuid4


@dataclass
class BaseEntity:
    id: str

    @staticmethod
    def generate_id():
        return str(uuid4())