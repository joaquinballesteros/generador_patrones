from abc import ABC, abstractmethod
from typing import Any

from benchmark.tests import BenchmarkTest


class BaseSuiteBuilder(ABC):
    """Interface for building benchmark test suites from mapping files."""

    def __init__(self, mapping_data: dict[str, Any]) -> None:
        self.mapping_data = mapping_data

    @abstractmethod
    def build_suite(self) -> list[BenchmarkTest]:
        """Build the benchmark test suite."""
        pass