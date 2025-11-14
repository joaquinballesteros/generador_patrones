from pathlib import Path
from typing import Dict, Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class AverageMethodsPerClassTest(BenchmarkTest):
    """
    Test de Calidad: Verifica que el número MEDIO de métodos por
    clase esté por debajo de un umbral.
    """
    
    def __init__(self, max_threshold: int = 10):
        """
        :param max_threshold: El número medio de métodos por clase.
                              (Un valor < 10 es común)
        """
        self.max_threshold = max_threshold
        super().__init__(name=f"Calidad: Media de Métodos por Clase < {self.max_threshold}")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: Dict[str, Any]) -> TestResult:
        
        metrics = metadata.get("metrics", {})
        
        # Usamos los conteos del AST (¡por eso los combinamos!)
        total_methods = metrics.get("total_methods", 0)
        total_classes = metrics.get("total_classes", 0)
        
        if total_classes == 0:
            # Evitar división por cero
            return TestResult(self.name, True, "OK. No se encontraron clases.")

        avg_methods = total_methods / total_classes
        
        if avg_methods <= self.max_threshold:
            msg = f"OK. Media de métodos/clase: {avg_methods:.1f} (Umbral: {self.max_threshold})"
            return TestResult(self.name, True, msg)
        else:
            msg = f"FALLO. Media de métodos/clase alta: {avg_methods:.1f}, "
            msg += f"superando el umbral de {self.max_threshold}."
            return TestResult(self.name, False, msg)