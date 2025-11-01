from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class FieldTypeTest(BenchmarkTest):
    """Structural test that verifies if a field has a compatible type (via annotation or
    inference), checking inheritance."""
    
    def __init__(self, class_name: str, field_name: str, expected_type: str):
        self.class_name = class_name
        self.field_name = field_name
        self.expected_type = expected_type
        super().__init__(name=f"Check Field Type: '{class_name}.{field_name}' is '{expected_type}'")

    def _check_inheritance(self, 
                           start_type: str, 
                           target_type: str, 
                           class_info: dict) -> bool:
        """Recursive helper to see if start_type is or inherits from target_type."""
        if not start_type:
            return False
        
        # 1. Direct check
        if start_type == target_type:
            return True

        # 2. Recursive inheritance check
        if start_type in class_info:
            bases = class_info[start_type].get("bases", [])
            for base in bases:
                if self._check_inheritance(base, target_type, class_info):
                    return True
        return False

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        try:
            metadata = handler.analyze_code_structure(project_path)
        except Exception as e:
            result = TestResult(self.name, False, f"Failed AST analysis: {e}")
            return result

        class_info = metadata.get("class_info", {})

        # 1. Validate that the class and field exist
        if self.class_name not in class_info:
            return TestResult(self.name, False, f"Class '{self.class_name}' NOT found.")

        attributes = class_info[self.class_name].get("attributes", {})
        if self.field_name not in attributes:
            return TestResult(self.name, False, f"Field '{self.field_name}' NOT found.")

        # 2. Extract types
        attr_data = attributes[self.field_name]
        annotated_type = attr_data.get("annotated_type")
        inferred_type = attr_data.get("inferred_type")
        
        if not annotated_type and not inferred_type:
            return TestResult(self.name, False, "Cannot determine type (neither annotated nor inferred).")

        # 3. Check compatibility (the key logic!)

        # Check annotated type (if exists)
        compatible_by_annotation = self._check_inheritance(
            annotated_type, self.expected_type, class_info
        )
        
        # Check infered type (if exists)
        compatible_by_inference = self._check_inheritance(
            inferred_type, self.expected_type, class_info
        )

        if compatible_by_annotation or compatible_by_inference:
            details = f"Annotated: '{annotated_type}', Inferred: '{inferred_type}'"
            return TestResult(self.name, True, f"Type compatible with '{self.expected_type}'.", details)
        else:
            details = f"Expected '{self.expected_type}'. "
            details += f"Annotated: '{annotated_type}', Inferred: '{inferred_type}'"
            return TestResult(self.name, False, "Incompatible field type.", details)