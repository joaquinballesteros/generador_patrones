from pathlib import Path
from typing import Dict, Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class ComplexMethodsCountTest(BenchmarkTest):
    """
    Test de Calidad: Verifica que el NÚMERO de métodos "complejos"
    (ej. CCN > 10) esté por debajo de un límite.
    """
    
    def __init__(self, max_allowed_count: int = 0):
        """
        :param max_allowed_count: El número de métodos complejos permitidos.
                                  Para 'Clean Code', este valor debe ser 0.
        """
        self.max_allowed_count = max_allowed_count
        super().__init__(name=f"Calidad: Núm. Métodos Complejos <= {max_allowed_count}")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: Dict[str, Any]) -> TestResult:
        
        metrics = metadata.get("metrics", {})
        
        # Esta métrica la calcula 'metrics_analyzer'
        found_count = metrics.get("complex_methods_count", 0)
        
        if found_count <= self.max_allowed_count:
            msg = f"OK. {found_count} métodos complejos encontrados (Límite: {self.max_allowed_count})"
            return TestResult(self.name, True, msg)
        else:
            msg = f"FALLO. {found_count} métodos complejos encontrados, "
            msg += f"superando el límite de {self.max_allowed_count}."
            return TestResult(self.name, False, msg)