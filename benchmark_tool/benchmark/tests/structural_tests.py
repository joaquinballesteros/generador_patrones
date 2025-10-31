from pathlib import Path
from .base_test import BenchmarkTest
from benchmark.handlers.base_handler import LanguageHandler, TestResult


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