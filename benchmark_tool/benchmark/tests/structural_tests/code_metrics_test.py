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
        super().__init__(name="Metrics: Source Code Summary")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        try:
            metadata = handler.analyze_code_structure(project_path)
            
            metrics = metadata.get("metrics")
            if not metrics:
                result = TestResult(self.name, False, "No se pudieron obtener métricas del handler.")
                result.test_name = self.name
                return result

            # --- ¡Mensaje de resultado mucho más completo! ---
            msg_parts = [
                f"Ficheros: {metrics.get('file_count', 0)}",
                f"LOC Total: {metrics.get('total_loc', 0)} (Código: {metrics.get('code_loc', 0)}, Comentarios: {metrics.get('comment_loc', 0)})",
                f"Clases: {metrics.get('total_classes', 0)} (Concretas: {metrics.get('concrete_class_count', 0)}, Interfaces: {metrics.get('interface_count', 0)})",
                f"Métodos: {metrics.get('method_count', 0)}"
            ]
            msg = " | ".join(msg_parts)
            
            # El test "pasa" y reporta todos los valores en 'details'
            result = TestResult(self.name, True, msg, details=metrics)
            result.test_name = self.name
            return result
        
        except Exception as e:
            result = TestResult(self.name, False, f"Error al calcular métricas: {e}")
            result.test_name = self.name
            return result