from pathlib import Path
from typing import Dict, Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class AverageComplexityTest(BenchmarkTest):
    """
    Test de Calidad: Verifica que la complejidad ciclomática (CCN)
    MEDIA de todo el proyecto esté por debajo de un umbral.
    """
    
    def __init__(self, max_threshold: float = 5.0):
        """
        :param max_threshold: El valor medio de CCN máximo permitido.
                              (Un valor < 5 es saludable, > 8 es preocupante)
        """
        self.max_threshold = max_threshold
        super().__init__(name=f"Calidad: Complejidad Media < {max_threshold}")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: Dict[str, Any]) -> TestResult:
        
        metrics = metadata.get("metrics", {})
        
        # Esta métrica la calcula 'metrics_analyzer'
        avg_ccn = metrics.get("average_complexity", 0.0)
        
        if avg_ccn <= self.max_threshold:
            msg = f"OK. Complejidad media: {avg_ccn:.2f} (Umbral: {self.max_threshold})"
            return TestResult(self.name, True, msg)
        else:
            msg = f"FALLO. Complejidad media: {avg_ccn:.2f}, "
            msg += f"superando el umbral de {self.max_threshold}."
            return TestResult(self.name, False, msg)