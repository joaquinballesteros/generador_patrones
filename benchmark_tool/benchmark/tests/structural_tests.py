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
        
class FieldExistsTest(BenchmarkTest):
    """
    Prueba estructural que verifica si una clase tiene un atributo
    (ya sea de instancia en __init__ o de clase).
    """
    
    def __init__(self, class_name: str, field_name: str):
        self.class_name = class_name
        self.field_name = field_name
        # Ojo: a menudo los atributos de composición son "privados"
        # Ej: self._strategy. Nuestra prueba debe buscar el nombre exacto.
        super().__init__(name=f"Revisar Campo: '{class_name}.{field_name}'")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        print(f"Ejecutando {self.name}...")
        try:
            metadata = handler.analyze_code_structure(project_path)
        except Exception as e:
            result = TestResult(self.name, False, f"Fallo el análisis AST: {e}")
            return result

        class_info = metadata.get("class_info", {})

        if self.class_name not in class_info:
            result = TestResult(self.name, False, f"Clase '{self.class_name}' NO encontrada.")
        else:
            found_fields = class_info[self.class_name].get("attributes", {}).keys()
            if self.field_name in found_fields:
                result = TestResult(self.name, True, "Campo de composición encontrado.")
            else:
                msg = f"Campo '{self.field_name}' NO encontrado en '{self.class_name}'."
                result = TestResult(self.name, False, msg)
        
        result.test_name = self.name
        return result

class MethodExistsTest(BenchmarkTest):
    """
    Prueba estructural que verifica si una clase define un método.
    """
    
    def __init__(self, class_name: str, method_name: str):
        self.class_name = class_name
        self.method_name = method_name
        super().__init__(name=f"Revisar Método: '{class_name}.{method_name}()'")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        print(f"Ejecutando {self.name}...")
        try:
            metadata = handler.analyze_code_structure(project_path)
        except Exception as e:
            result = TestResult(self.name, False, f"Fallo el análisis AST: {e}")
            return result

        class_info = metadata.get("class_info", {})

        if self.class_name not in class_info:
            result = TestResult(self.name, False, f"Clase '{self.class_name}' NO encontrada.")
        else:
            # Es idéntico a FieldExistsTest, solo cambia la clave
            found_methods = class_info[self.class_name].get("methods", [])
            if self.method_name in found_methods:
                result = TestResult(self.name, True, "Método encontrado.")
            else:
                msg = f"Método '{self.method_name}()' NO encontrado en '{self.class_name}'."
                result = TestResult(self.name, False, msg)
        
        result.test_name = self.name
        return result


class FieldTypeTest(BenchmarkTest):
    """
    Prueba que si un campo tiene un tipo compatible (por anotación o
    inferencia), verificando la herencia.
    """
    
    def __init__(self, class_name: str, field_name: str, expected_type: str):
        self.class_name = class_name
        self.field_name = field_name
        self.expected_type = expected_type
        super().__init__(name=f"Revisar Tipo Campo: '{class_name}.{field_name}' es '{expected_type}'")

    def _check_inheritance(self, 
                           start_type: str, 
                           target_type: str, 
                           class_info: dict) -> bool:
        """
        Helper recursivo para ver si start_type es o hereda de target_type.
        """
        if not start_type:
            return False
        
        # 1. Comprobación directa
        if start_type == target_type:
            return True
        
        # 2. Comprobación recursiva de herencia
        if start_type in class_info:
            bases = class_info[start_type].get("bases", [])
            for base in bases:
                if self._check_inheritance(base, target_type, class_info):
                    return True
        return False

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        print(f"Ejecutando {self.name}...")
        try:
            metadata = handler.analyze_code_structure(project_path)
        except Exception as e:
            result = TestResult(self.name, False, f"Fallo el análisis AST: {e}")
            return result

        class_info = metadata.get("class_info", {})

        # 1. Validar que la clase y el campo existen
        if self.class_name not in class_info:
            return TestResult(self.name, False, f"Clase '{self.class_name}' NO encontrada.")
        
        attributes = class_info[self.class_name].get("attributes", {})
        if self.field_name not in attributes:
            return TestResult(self.name, False, f"Campo '{self.field_name}' NO encontrado.")

        # 2. Extraer tipos
        attr_data = attributes[self.field_name]
        annotated_type = attr_data.get("annotated_type")
        inferred_type = attr_data.get("inferred_type")
        
        if not annotated_type and not inferred_type:
            return TestResult(self.name, False, "No se pudo determinar el tipo (ni anotado ni inferido).")

        # 3. Comprobar compatibilidad (¡La lógica clave!)
        
        # Comprobar tipo anotado (si existe)
        compatible_by_annotation = self._check_inheritance(
            annotated_type, self.expected_type, class_info
        )
        
        # Comprobar tipo inferido (si existe)
        compatible_by_inference = self._check_inheritance(
            inferred_type, self.expected_type, class_info
        )

        if compatible_by_annotation or compatible_by_inference:
            details = f"Anotado: '{annotated_type}', Inferido: '{inferred_type}'"
            return TestResult(self.name, True, f"Tipo compatible con '{self.expected_type}'.", details)
        else:
            details = f"Se esperaba '{self.expected_type}'. "
            details += f"Anotado: '{annotated_type}', Inferido: '{inferred_type}'"
            return TestResult(self.name, False, "Tipo de campo incompatible.", details)