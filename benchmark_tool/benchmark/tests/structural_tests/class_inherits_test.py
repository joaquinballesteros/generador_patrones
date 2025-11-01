from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class ClassInheritsTest(BenchmarkTest):
    """Structural test that verifies if a class inherits (directly) from another class."""
    
    def __init__(self, child_class: str, parent_class: str):
        """
        :param child_class: Name of the child class (e.g., "CreditCardPayment")
        :param parent_class: Name of the base class (e.g., "IPaymentStrategy")
        """
        self.child_class = child_class
        self.parent_class = parent_class
        super().__init__(name=f"Check Inheritance: '{child_class}' -> '{parent_class}'")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        try:
            metadata = handler.analyze_code_structure(project_path)
        except Exception as e:
            return TestResult(self.name, False, f"Failed AST analysis: {e}")

        # Get the class information dictionary
        class_info = metadata.get("class_info", {})

        # 1. Verify that the child class exists
        if self.child_class not in class_info:
            return TestResult(self.name, False, f"Child class '{self.child_class}' NOT found.")

        # 2. Get its base classes
        found_bases = class_info[self.child_class].get("bases", [])

        # 3. Check if the parent class is in the base classes list
        if self.parent_class in found_bases:
            return TestResult(self.name, True, "Inheritance confirmed.")
        else:
            msg = f"Child class '{self.child_class}' does NOT inherit from '{self.parent_class}'."
            if found_bases:
                msg += f" (Found bases: {found_bases})"
            else:
                msg += " (No base classes found)"
            return TestResult(self.name, False, msg)
