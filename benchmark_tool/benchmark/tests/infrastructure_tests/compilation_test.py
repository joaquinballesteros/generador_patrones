from pathlib import Path
from typing import Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class CompilationTest(BenchmarkTest):
    """Structural test that verifies if the project compiles (or is syntactically valid)."""
    
    def __init__(self):
        super().__init__(name="Compilation test")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: dict[str, Any]) -> TestResult:
        """Delegates the execution to the handler."""
        result = handler.run_compilation(project_path)
        result.test_name = self.name 
        return result
    