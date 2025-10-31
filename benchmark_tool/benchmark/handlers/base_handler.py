from abc import ABC, abstractmethod
from pathlib import Path


class TestResult:
    """A simple Data Transfer Object (DTO) for passing results."""
    
    def __init__(self, 
                 test_name: str, 
                 success: bool, 
                 message: str, 
                 details: dict = None) -> None:
        self.test_name = test_name
        self.success = success
        self.message = message
        self.details = details or {}

    def __repr__(self) -> str:
        status = "✅ SUCCESS" if self.success else "❌ FAILURE"
        return f"[{status}] {self.test_name}: {self.message}"


class LanguageHandler(ABC):
    """
    Define la 'Estrategia' para manejar un lenguaje específico.
    Cada método operará sobre un 'project_path' descomprimido.
    """
    
    @abstractmethod
    def setup_environment(self, project_path: Path) -> TestResult:
        """Prepara el entorno. Ej: 'pip install', 'mvn clean'"""
        pass

    @abstractmethod
    def run_compilation(self, project_path: Path) -> TestResult:
        """Prueba de compilación (estructural)."""
        pass

    @abstractmethod
    def run_behavioral_tests(self, project_path: Path) -> TestResult:
        """Ejecuta la suite de tests unitarios del proyecto."""
        pass

    @abstractmethod
    def analyze_code_structure(self, project_path: Path) -> dict:
        """
        Analiza el AST, cuenta líneas, etc. 
        Devuelve metadatos para otras pruebas.
        """
        pass
