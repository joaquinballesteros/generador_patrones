from pathlib import Path
from .base_test import BenchmarkTest
from benchmark.handlers.base_handler import LanguageHandler, TestResult


class CompilationTest(BenchmarkTest):
    """
    Prueba estructural que verifica si el proyecto compila 
    (o es sintácticamente válido).
    """
    
    def __init__(self):
        super().__init__(name="Prueba de Compilación")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        """
        Delega la ejecución al handler. 
        Esta prueba no sabe qué handler está usando.
        """
        print(f"Ejecutando {self.name}...")
        
        # ¡Magia! La prueba le dice al handler "haz lo tuyo"
        result = handler.run_compilation(project_path)
        
        # La prueba puede "envolver" el resultado si quiere, 
        # pero para este caso, el resultado del handler es suficiente.
        # Solo re-asignamos el nombre para que sea el de la prueba.
        result.test_name = self.name 
        return result