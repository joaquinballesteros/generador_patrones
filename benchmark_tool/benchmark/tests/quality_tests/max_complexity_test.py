from pathlib import Path
from typing import Dict, Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class MaxComplexityTest(BenchmarkTest):
    """
    Test de Calidad: Verifica que ningún método supere un umbral
    de complejidad ciclomática (CCN).
    """
    
    def __init__(self, threshold: int = 10):
        """
        :param threshold: El valor máximo de CCN permitido.
                          (10 es un estándar común de 'Clean Code')
        """
        self.threshold = threshold
        super().__init__(name=f"Calidad: Complejidad Máxima < {threshold}")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: Dict[str, Any]) -> TestResult:
        
        # Este test solo necesita 'metadata', ignora lo demás
        metrics = metadata.get("metrics", {})
        
        max_ccn = metrics.get("max_complexity", 0)
        
        if max_ccn <= self.threshold:
            msg = f"OK. La complejidad máxima es {max_ccn} (Umbral: {self.threshold})"
            return TestResult(self.name, True, msg)
        else:
            msg = f"FALLO. La complejidad máxima es {max_ccn}, "
            msg += f"superando el umbral de {self.threshold}."
            return TestResult(self.name, False, msg)