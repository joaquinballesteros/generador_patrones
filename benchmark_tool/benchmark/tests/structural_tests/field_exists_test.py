from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class FieldExistsTest(BenchmarkTest):
    """Structural test that checks if a class has a specific attribute 
    (either instance in __init__ or class).
    """
    
    def __init__(self, class_name: str, field_name: str):
        self.class_name = class_name
        self.field_name = field_name
        # Ojo: a menudo los atributos de composición son "privados"
        # Ej: self._strategy. Nuestra prueba debe buscar el nombre exacto.
        super().__init__(name=f"Check Field: '{class_name}.{field_name}'")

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
            found_fields = class_info[self.class_name].get("attributes", {}).keys()
            if self.field_name in found_fields:
                result = TestResult(self.name, True, "Composition field found.")
            else:
                msg = f"Field '{self.field_name}' NOT found in '{self.class_name}'."
                result = TestResult(self.name, False, msg)
        
        result.test_name = self.name
        return result
