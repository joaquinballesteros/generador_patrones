from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from benchmark.core import TestResult
from benchmark.handlers import LanguageHandler


class BenchmarkTest(ABC):
    """Define the 'Test' for a specific benchmark."""
    
    def __init__(self, name: str):
        self.name = name

    @abstractmethod
    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: dict[str, Any]) -> TestResult:
        """Execute this specific test using the appropriate handler."""
        pass

    def __repr__(self) -> str:
        return f"[Test: {self.name}]"