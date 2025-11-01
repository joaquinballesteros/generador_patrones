from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class ConformanceTest(BenchmarkTest):
    """Build and run a dynamic conformance test."""

    def __init__(self, template_name: str, class_roles: dict, method_roles: dict) -> None:
        self.template_name = template_name
        self.class_roles = class_roles    # ej: {"context": "ShoppingCart", ...}
        self.method_roles = method_roles  # ej: {"context_exec": "checkout", ...}
        super().__init__(name="Conformance Tests (Dynamic)")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        # 1. Obtenemos TODOS los metadatos del AST
        try:
            metadata = handler.analyze_code_structure(project_path)
            class_info = metadata.get("class_info", {})
        except Exception as e:
            return TestResult(self.name, False, f"Failed AST analysis: {e}")

        # 2. Construimos el contexto Jinja
        context_data = {}
        try:
            # Añadimos los nombres de los métodos
            context_data.update(self.method_roles)
            
            # Buscamos clases y sus módulos
            for role, class_name in self.class_roles.items():
                if class_name not in class_info:
                    raise KeyError(f"Class '{class_name}' (role: {role}) not found.")
                
                module_path = class_info[class_name]["module_path"]
                
                context_data[f"{role}_class"] = class_name 
                context_data[f"{role}_module"] = module_path
        
            # Extraer los argumentos del método de ejecución del contexto
            context_class_name = self.class_roles["context"]
            exec_method_name = self.method_roles["context_exec"]
            
            if context_class_name not in class_info:
                 raise KeyError(f"Clase de contexto '{context_class_name}' no encontrada.")
            if exec_method_name not in class_info[context_class_name]["methods"]:
                raise KeyError(f"Método '{exec_method_name}' no encontrado en '{context_class_name}'.")

            # Obtenemos la lista de argumentos (ej: ['amount', 'currency'])
            method_args = class_info[context_class_name]["methods"][exec_method_name]["args"]
            context_data["context_exec_args"] = method_args

        except KeyError as e:
            msg = f"Could not build the test: {e}"
            return TestResult(self.name, False, msg)

        # 3. Llamamos al handler con el contexto COMPLETO
        result = handler.run_conformance_tests(
            project_path, 
            template_name=self.template_name,
            context_data=context_data
        )
        
        result.test_name = self.name
        return result