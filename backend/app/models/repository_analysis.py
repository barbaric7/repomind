from dataclasses import dataclass, field

from app.entities.class_entity import ClassEntity
from app.entities.function_entity import FunctionEntity
from app.entities.import_entity import ImportEntity
from app.entities.call_entity import CallEntity


@dataclass
class RepositoryAnalysis:

    functions: list[FunctionEntity] = field(default_factory=list)

    classes: list[ClassEntity] = field(default_factory=list)

    imports: list[ImportEntity] = field(default_factory=list)

    calls: list[CallEntity] = field(default_factory=list)