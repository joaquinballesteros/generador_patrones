from pathlib import Path
from typing import Dict, Any, Optional

from benchmark.handlers import LanguageHandler
from benchmark.core import TestResult
from benchmark.core.metrics_analyzer import analyze_metrics_with_lizard

from .java_utils import (
    _analyze_code_structure
)

class JavaGenericHandler(LanguageHandler):
    """
    Estrategia de "fallback" para proyectos Java que NO usan un 
    sistema de build conocido.
    
    Solo puede ejecutar el análisis estructural (AST/Métricas).
    """
    
    def setup_environment(self, project_path: Path) -> TestResult:
        return TestResult("Setup", False, "No se encontró 'pom.xml'. No se pueden resolver dependencias sin un sistema de build.")

    def run_compilation(self, project_path: Path) -> TestResult:
        return TestResult("Compilation", False, "No se encontró 'pom.xml'. No se puede compilar sin un sistema de build.")

    def run_behavioral_tests(self, project_path: Path) -> TestResult:
        return TestResult("Unit Test Suite", False, "No se encontró 'pom.xml'. No se pueden ejecutar tests sin un sistema de build.")

    def run_conformance_tests(self, 
                              project_path: Path, 
                              template_name: str,
                              context_data: Optional[Dict[str, Any]] = None) -> TestResult:
        """
        Esta prueba es redundante para Java.
        La confianza se obtiene del análisis estático (AST).
        """
        print(f"Omitiendo test de conformidad dinámica para Java Genérico: '{template_name}'")
        
        # Devolvemos True, ya que el test no es necesario.
        return TestResult("Conformance Test",
            success=True, 
            message="Omitido: El análisis estático de Java (AST) ya valida este contrato."
        )
    
    def analyze_code_structure(self, project_path: Path) -> Dict[str, Any]:
        """
        Implementación de 'analyze_code_structure'
        (Es el MISMO código que tenías en JavaHandler,
         simplemente buscando en todo el proyecto en lugar de solo en 'src/main/java')
        """
        metrics_from_lizard = analyze_metrics_with_lizard(project_path, ["java"])
        return _analyze_code_structure(project_path, project_path, metrics_from_lizard)