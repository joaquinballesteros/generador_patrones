from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class UnitTestsPassTest(BenchmarkTest):
    """Behavioral test that runs the project's unit test suite and verifies that all pass."""
    
    def __init__(self):
        super().__init__(name="Behavioral Tests (Unit Tests)")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        """Delegates the execution to the handler."""
        result = handler.run_behavioral_tests(project_path)
        result.test_name = self.name
        return result
