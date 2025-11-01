from abc import ABC, abstractmethod
from pathlib import Path
from typing import Any

from benchmark.core import TestResult


class LanguageHandler(ABC):
    """Define the 'Strategy' for handling a specific programming language.
    Each method will operate on a decompressed 'project_path'.
    """

    @abstractmethod
    def setup_environment(self, project_path: Path) -> TestResult:
        """Setting up the environment. E.g.: 'pip install', 'mvn clean'"""
        pass

    @abstractmethod
    def run_compilation(self, project_path: Path) -> TestResult:
        """Structural compilation test."""
        pass

    @abstractmethod
    def run_behavioral_tests(self, project_path: Path) -> TestResult:
        """Running the project's unit test suite."""
        pass

    @abstractmethod
    def run_conformance_tests(self, project_path: Path, template_name: str) -> TestResult:
        """Runs a conformance test based on a provided template."""
        pass

    @abstractmethod
    def analyze_code_structure(self, project_path: Path) -> dict[Any, Any]:
        """Analyzes the AST, counts lines, etc. Returns metadata for other tests."""
        pass
