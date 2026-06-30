from pathlib import Path

from app.entities.function import FunctionEntity
from app.entities.class import ClassEntity

class EntityBuilder:

    @staticmethod
    def build_function(name, language, file_path, start, end):

        return FunctionEntity(
            id=FunctionEntity.generate_id(),
            name=name,
            language=language,
            file_path=str(file_path),
            start_line=start,
            end_line=end,
        )

    @staticmethod
    def build_class(name, language, file_path, start, end):

        return ClassEntity(
            id=ClassEntity.generate_id(),
            name=name,
            language=language,
            file_path=str(file_path),
            start_line=start,
            end_line=end,
        )