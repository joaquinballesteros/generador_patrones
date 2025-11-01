from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class InterfaceContractTest(BenchmarkTest):
    """Structural test that verifies interface contract adherence.

    This test checks that all classes inheriting from an interface
    implement a specific method with the SAME signature (same arguments).
    This validates the Liskov Substitution Principle (LSP).
    """
    
    def __init__(self, interface_class: str, interface_method: str) -> None:
        self.interface_class = interface_class
        self.interface_method = interface_method
        super().__init__(name=f"Check Interface Contract ({interface_class}.{interface_method})")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        try:
            metadata = handler.analyze_code_structure(project_path)
            class_info = metadata.get("class_info", {})
        except Exception as e:
            result = TestResult(self.name, False, f"Failed AST analysis: {e}")
            return result

        # 1. Find the target signature (the one from the interface)
        target_signature = None
        if self.interface_class in class_info:
            if self.interface_method in class_info[self.interface_class].get("methods", {}):
                target_signature = class_info[self.interface_class]["methods"][self.interface_method]["args"]
            else:
                msg = f"Method '{self.interface_method}' NOT found in interface '{self.interface_class}'."
                return TestResult(self.name, False, msg, {"name": self.name})
        else:
            msg = f"Interface '{self.interface_class}' NOT found."
            return TestResult(self.name, False, msg, {"name": self.name})

        # 2. Find all inheriting classes and compare their signatures
        failed_classes_details = [] 
        passed_classes_names = []

        for class_name, data in class_info.items():
            if class_name == self.interface_class:
                continue # No te compares contigo mismo

            # ¿Esta clase implementa la interfaz?
            if self.interface_class in data.get("bases", []):
                
                # a) Does it have the method?
                if self.interface_method not in data.get("methods", {}):
                    failed_classes_details.append(f"{class_name} (missing method)")
                    continue

                # b) Signature coincidence?
                concrete_signature = data["methods"][self.interface_method]["args"]
                if concrete_signature == target_signature:
                    passed_classes_names.append(class_name)
                else:
                    failed_classes_details.append(f"{class_name} (firma: {concrete_signature}, se esperaba: {target_signature})")

        # 3. Evaluate the result
        total_checked = len(passed_classes_names) + len(failed_classes_details)
        if total_checked == 0:
            result = TestResult(self.name, False, "No concrete class(es) implementing the interface were found.")
        elif len(failed_classes_details) > 0:
            # Hay fallos
            msg = (f"Broken Contract. {len(passed_classes_names)}/{total_checked} classes OK. "
                   f"Failures: {', '.join(failed_classes_details)}")
            result = TestResult(self.name, False, msg, details={"passes": passed_classes_names, "failures": failed_classes_details})
        
        else:
            # Todo pasó
            msg = (f"Contract verified. {len(passed_classes_names)}/{total_checked} classes OK: "
                   f"{', '.join(passed_classes_names)}")
            result = TestResult(self.name, True, msg, details={"passes": passed_classes_names})
        return result