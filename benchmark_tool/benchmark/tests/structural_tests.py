from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class CompilationTest(BenchmarkTest):
    """Structural test that verifies if the project compiles (or is syntactically valid)."""
    
    def __init__(self):
        super().__init__(name="Compilation test")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        """Delegates the execution to the handler."""
        
        # ¡Magia! La prueba le dice al handler "haz lo tuyo"
        result = handler.run_compilation(project_path)
        
        # La prueba puede "envolver" el resultado si quiere, 
        # pero para este caso, el resultado del handler es suficiente.
        # Solo re-asignamos el nombre para que sea el de la prueba.
        result.test_name = self.name 
        return result
    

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
        # The test name will be dynamic, e.g., "Check Class 'ShoppingCart'"
        super().__init__(name=f"Check Class '{class_name}'")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        """Uses the handler to analyze the structure and looks for the class."""
        try:
            # 1. Get metadata from the handler.
            #    We don't know if it's Python, Java... we just ask for the data.
            metadata = handler.analyze_code_structure(project_path)
        except Exception as e:
            return TestResult(self.name, False, f"Failed AST analysis: {e}")

        # 2. Search the metadata
        found_classes = metadata.get("class_info", {}).keys()
        
        class_is_present = self.class_name in found_classes
        
        # 3. Evaluamos el resultado
        if self.required:
            if class_is_present:
                return TestResult(self.name, True, f"Class '{self.class_name}' found.")
            else:
                return TestResult(self.name, False, f"Required class '{self.class_name}' NOT found.")
        else:
            # 'required' is False, so we're checking that it DOES NOT exist
            if class_is_present:
                return TestResult(self.name, False, f"Forbidden class '{self.class_name}' FOUND.")
            else:
                return TestResult(self.name, True, f"Forbidden class '{self.class_name}' not found (correct).")
            

class ClassInheritsTest(BenchmarkTest):
    """
    Prueba estructural que verifica si una clase hereda (directamente) 
    de otra clase base.
    """
    
    def __init__(self, child_class: str, parent_class: str):
        """
        :param child_class: El nombre de la clase hija (ej: "CreditCardPayment")
        :param parent_class: El nombre de la clase base (ej: "IPaymentStrategy")
        """
        self.child_class = child_class
        self.parent_class = parent_class
        super().__init__(name=f"Revisar Herencia: '{child_class}' -> '{parent_class}'")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        print(f"Ejecutando {self.name}...")
        try:
            metadata = handler.analyze_code_structure(project_path)
        except Exception as e:
            return TestResult(self.name, False, f"Fallo el análisis AST: {e}")

        # Obtenemos el diccionario de información de clases
        class_info = metadata.get("class_info", {})

        # 1. Verificar que la clase hija exista
        if self.child_class not in class_info:
            return TestResult(self.name, False, f"Clase hija '{self.child_class}' NO encontrada.")

        # 2. Obtener sus clases base
        found_bases = class_info[self.child_class].get("bases", [])

        # 3. Comprobar si la clase padre está en la lista de bases
        if self.parent_class in found_bases:
            return TestResult(self.name, True, "Herencia confirmada.")
        else:
            msg = f"Clase '{self.child_class}' NO hereda de '{self.parent_class}'."
            if found_bases:
                msg += f" (Bases encontradas: {found_bases})"
            else:
                msg += " (No se encontraron clases base)"
            return TestResult(self.name, False, msg)