from pathlib import Path
from typing import Any

from benchmark.core import TestResult
from benchmark.core.mapping_resolver import resolve_fqcn, AmbiguityError
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class ClassExistsTest(BenchmarkTest):
    """Structural test that verifies if a class with a specific name exists in the source code."""
    
    def __init__(self, class_name: str, required: bool = True):
        """Initialize the test.

        :param class_name: Exact name of the class to search for (case-sensitive).
        :param required: If True, fails if NOT found.
                         If False, fails if found (useful for anti-patterns).
        """
        self.class_name = class_name
        self.required = required
        super().__init__(name=f"Check Class '{class_name}'")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: dict[str, Any]) -> TestResult:
        """Uses the handler to analyze the structure and looks for the class."""
        class_info = metadata.get("class_info", {})
        
        try:
            fqcn = resolve_fqcn(class_info, self.class_name)
            print(f'Class FQCN: {fqcn}')
            if self.required:
                return TestResult(self.name, True, f"Class '{self.class_name}' found (as: {fqcn}).")
            else:
                return TestResult(self.name, False, f"Forbidden class '{self.class_name}' FOUND (as: {fqcn}).")
        except KeyError:
            if self.required:
                return TestResult(self.name, False, f"Required class '{self.class_name}' NOT found.")
            else:
                return TestResult(self.name, True, f"Forbidden class '{self.class_name}' not found (correct).")
        except AmbiguityError as e:
            return TestResult(self.name, False, f"Test failed: {e}")