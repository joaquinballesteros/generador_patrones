from pathlib import Path
from typing import Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class CodeMetricsTest(BenchmarkTest):
    """Metrics Test that extracts a summary of code metrics from source code (LOC, Classes, Methods, etc.)."""
    
    def __init__(self):
        super().__init__(name="Metrics: Complexity and Size")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: dict[str, Any] # <-- 1. Recibir metadata
               ) -> TestResult:
        """Uses the pre-calculated metadata to report on metrics."""
        try:            
            metrics = metadata.get("metrics")
            if not metrics:
                result = TestResult(self.name, False, "Could not obtain metrics from the handler.")
                return result

            msg_parts = [
                f"LOC (Code): {metrics.get('code_loc', 0)}",
                f"Classes: {metrics.get('total_classes', 0)}",
                f"Average Complexity/Method: {metrics.get('average_complexity', 0):.2f}"
            ]
            msg = " | ".join(msg_parts)

            result = TestResult(self.name, True, msg, details=metrics)
            return result
        
        except Exception as e:
            result = TestResult(self.name, False, f"Error calculating metrics: {e}")
            return result