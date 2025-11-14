from pathlib import Path
from typing import Dict, Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class AverageFunctionLengthTest(BenchmarkTest):
    """
    Test de Calidad: Verifica que la longitud media de las funciones (NLOC)
    esté por debajo de un umbral.
    """
    
    def __init__(self, threshold: int = 20):
        """
        :param threshold: El NLOC medio máximo permitido.
        """
        self.threshold = threshold
        super().__init__(name=f"Calidad: Longitud Media de Función < {threshold} NLOC")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: Dict[str, Any]) -> TestResult:
        
        metrics = metadata.get("metrics", {})
        
        code_loc = metrics.get("code_loc", 0)
        total_methods = metrics.get("total_methods", 0)
        
        if total_methods == 0:
            return TestResult(self.name, True, "OK. No se encontraron métodos.")

        avg_length = code_loc / total_methods
        
        if avg_length <= self.threshold:
            msg = f"OK. Longitud media: {avg_length:.1f} NLOC (Umbral: {self.threshold})"
            return TestResult(self.name, True, msg)
        else:
            msg = f"FALLO. Longitud media: {avg_length:.1f} NLOC, "
            msg += f"superando el umbral de {self.threshold}."
            return TestResult(self.name, False, msg)