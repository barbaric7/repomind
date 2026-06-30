from dataclasses import dataclass
from typing import Any


@dataclass
class ASTNode:

    type: str

    text: str

    start_line: int

    end_line: int

    children: list["ASTNode"]

    raw_node: Any = None