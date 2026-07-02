from abc import ABC, abstractmethod
from pathlib import Path


class BaseParser(ABC):

    @abstractmethod
    def parse(self, file_path: Path):
        pass

    @abstractmethod
    def extract_functions(self, tree):
        pass

    @abstractmethod
    def extract_classes(self, tree):
        pass

    @abstractmethod
    def extract_imports(self, tree):
        pass