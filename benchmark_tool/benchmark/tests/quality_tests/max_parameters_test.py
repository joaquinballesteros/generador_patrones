from pathlib import Path
from typing import Dict, Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class MaxParametersTest(BenchmarkTest):
    """
    Test de Calidad: Verifica que ningún método tenga demasiados
    parámetros (un 'code smell' conocido).
    """
    
    def __init__(self, threshold: int = 4):
        """
        :param threshold: El número máximo de parámetros permitidos.
        """
        self.threshold = threshold
        super().__init__(name=f"Calidad: Parámetros Máximos <= {threshold}")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: Dict[str, Any]) -> TestResult:
        
        metrics = metadata.get("metrics", {})
        
        max_params = metrics.get("max_parameters", 0)
        
        if max_params <= self.threshold:
            msg = f"OK. El máx. de parámetros es {max_params} (Umbral: {self.threshold})"
            return TestResult(self.name, True, msg)
        else:
            msg = f"FALLO. Se encontró un método con {max_params} parámetros, "
            msg += f"superando el umbral de {self.threshold}."
            return TestResult(self.name, False, msg)