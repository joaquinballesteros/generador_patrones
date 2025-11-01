from abc import ABC, abstractmethod
from pathlib import Path

from benchmark.core import TestResult
from benchmark.handlers import LanguageHandler


class BenchmarkTest(ABC):
    """Define the 'Test' for a specific benchmark."""
    
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        """Execute this specific test using the appropriate handler."""
        pass
