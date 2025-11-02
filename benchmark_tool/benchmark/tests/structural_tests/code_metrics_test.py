from pathlib import Path

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class CodeMetricsTest(BenchmarkTest):
    """Metrics Test that extracts a summary of code metrics from source code (LOC, Classes, Methods, etc.)."""
    
    def __init__(self):
        super().__init__(name="Metrics: Complexity and Size")

    def execute(self, project_path: Path, handler: LanguageHandler) -> TestResult:
        try:
            metadata = handler.analyze_code_structure(project_path)
            
            metrics = metadata.get("metrics")
            if not metrics:
                result = TestResult(self.name, False, "Could not obtain metrics from the handler.")
                return result

            # Result message focused on key metrics!
            msg_parts = [
                f"LOC (Code): {metrics.get('code_loc', 0)}",
                f"Classes: {metrics.get('total_classes', 0)}",
                f"Average Complexity/Method: {metrics.get('average_complexity', 0):.2f}"
            ]
            msg = " | ".join(msg_parts)

            # The test "passes" and reports ALL values in 'details'
            result = TestResult(self.name, True, msg, details=metrics)
            return result
        
        except Exception as e:
            result = TestResult(self.name, False, f"Error calculating metrics: {e}")
            return result