from abc import ABC, abstractmethod
from pathlib import Path

from benchmark.core import TestResult
from benchmark.handlers import LanguageHandler


class BenchmarkTest(ABC):
    """
    Define la 'Estrategia' para una prueba de benchmark específica.
    """
    
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        """
        Ejecuta esta prueba específica usando el handler apropiado.
        """
        pass
