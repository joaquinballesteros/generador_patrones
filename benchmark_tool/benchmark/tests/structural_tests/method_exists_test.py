from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class MethodExistsTest(BenchmarkTest):
    """Structural test that verifies if a class defines a method."""
    
    def __init__(self, class_name: str, method_name: str):
        self.class_name = class_name
        self.method_name = method_name
        super().__init__(name=f"Check Method: '{class_name}.{method_name}()'")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        try:
            metadata = handler.analyze_code_structure(project_path)
        except Exception as e:
            result = TestResult(self.name, False, f"Failed AST analysis: {e}")
            return result

        class_info = metadata.get("class_info", {})

        if self.class_name not in class_info:
            result = TestResult(self.name, False, f"Class '{self.class_name}' NOT found.")
        else:
            # It's identical to FieldExistsTest, just changes the key
            found_methods = class_info[self.class_name].get("methods", {}).keys()
            if self.method_name in found_methods:
                result = TestResult(self.name, True, "Method found.")
            else:
                msg = f"Method '{self.method_name}()' NOT found in '{self.class_name}'."
                result = TestResult(self.name, False, msg)
        
        result.test_name = self.name
        return result
