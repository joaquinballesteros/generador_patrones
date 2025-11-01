from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class CodeMetricsTest(BenchmarkTest):
    """
    Una prueba de Métrica que extrae un resumen de las métricas
    del código fuente (LOC, Clases, Métodos, etc.).
    """
    
    def __init__(self):
        super().__init__(name="Metrics: Complexity and Size")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        print(f"Ejecutando {self.name}...")
        try:
            metadata = handler.analyze_code_structure(project_path)
            
            metrics = metadata.get("metrics")
            if not metrics:
                result = TestResult(self.name, False, "No se pudieron obtener métricas del handler.")
                return result

            # --- ¡Mensaje de resultado enfocado en métricas clave! ---
            msg_parts = [
                f"LOC (Código): {metrics.get('code_loc', 0)}",
                f"Clases: {metrics.get('total_classes', 0)}",
                f"Complejidad Promedio/Método: {metrics.get('average_complexity', 0):.2f}"
            ]
            msg = " | ".join(msg_parts)
            
            # El test "pasa" y reporta TODOS los valores en 'details'
            # para que los informes (JSON/CSV) los tengan.
            result = TestResult(self.name, True, msg, details=metrics)
            return result
        
        except Exception as e:
            result = TestResult(self.name, False, f"Error al calcular métricas: {e}")
            return result