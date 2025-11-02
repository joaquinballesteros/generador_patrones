from typing import Any
from pathlib import Path

from benchmark.core.results import TestResult
from .base_formatter import ReportFormatter


class ReportGenerator:
    """Prepares report data and uses a 'Formatter' strategy to generate the output file."""

    def __init__(self, project_name: str, results: list[TestResult]) -> None:
        self.project_name = project_name
        self.results = results

    def _build_report_data(self) -> dict[str, Any]:
        """Create the universal data dictionary that any formatter can use."""
        total_tests = len(self.results)
        tests_passed = sum(1 for res in self.results if res.success)
        tests_failed = total_tests - tests_passed
        success_rate = (tests_passed / total_tests * 100) if total_tests > 0 else 0

        # Convert TestResult objects to dicts
        results_data = [res.to_dict() for res in self.results]

        return {
            "project_name": self.project_name,
            "summary": {
                "total_tests": total_tests,
                "tests_passed": tests_passed,
                "tests_failed": tests_failed,
                "success_rate": success_rate,
            },
            "results": results_data
        }

    def generate(self, formatter: ReportFormatter, output_path: Path) -> None:
        """Generates the report using the provided formatting strategy."""
        print(f"  ⚙️  Generating report ({output_path.suffix})...")
        report_data = self._build_report_data()
        content = formatter.format(report_data)
        output_path.write_text(content, encoding="utf-8")
        print(f"    📋 Report generated at: {output_path}")