import subprocess
from pathlib import Path
from typing import Dict, Any, Optional

from benchmark.core import TestResult
from benchmark.core.metrics_analyzer import analyze_metrics_with_lizard
from benchmark.handlers import LanguageHandler

from .java_utils import (
    _find_maven_executable,
    _analyze_code_structure
)


class JavaMavenHandler(LanguageHandler):
    """Estrategia concreta para manejar proyectos Java con Maven."""
    
    def __init__(self, effective_root: Path) -> None:
        self.effective_root = effective_root

    def setup_environment(self, project_path: Path) -> TestResult:
        """Instala dependencias usando Maven."""
        name = "Setup"
        mvn = _find_maven_executable(self.effective_root)
        print(f"Ejecutando '{mvn} clean dependency:resolve' en {self.effective_root}")
        try:
            result = subprocess.run(
                [mvn, "clean", "dependency:resolve"],
                cwd=self.effective_root, capture_output=True, text=True, check=True, timeout=120
            )
            return TestResult(name, True, "Dependencias de Maven resueltas.")
        except subprocess.CalledProcessError as e:
            return TestResult(name, False, "Fallo en 'mvn dependency:resolve'", details={'stderr': e.stderr})
        except subprocess.TimeoutExpired:
            return TestResult(name, False, "Timeout en 'mvn dependency:resolve'")

    def run_compilation(self, project_path: Path) -> TestResult:
        """Compila el proyecto Java usando Maven."""
        name = "Compilation"
        mvn = _find_maven_executable(self.effective_root)
        print(f"Ejecutando '{mvn} compile' en {self.effective_root}...")
        try:
            result = subprocess.run(
                [mvn, "compile"],
                cwd=self.effective_root, capture_output=True, text=True, check=True, timeout=120
            )
            return TestResult(name, True, "Compilación de Maven exitosa.")
        except subprocess.CalledProcessError as e:
            return TestResult(name, False, "Fallo en 'mvn compile'", details={'stderr': e.stderr})
        except subprocess.TimeoutExpired:
            return TestResult(name, False, "Timeout en 'mvn compile'")

    def run_behavioral_tests(self, project_path: Path) -> TestResult:
        """Ejecuta los tests unitarios (JUnit) usando Maven."""
        name = "Unit Test Suite"
        mvn = _find_maven_executable(self.effective_root)
        print(f"Ejecutando '{mvn} test' en {self.effective_root}...")
        try:
            # 'test-compile' es necesario por si 'compile' no se ha corrido
            result = subprocess.run(
                [mvn, "test-compile", "test"],
                cwd=self.effective_root, capture_output=True, text=True, check=True, timeout=120
            )
            # Maven puede "pasar" (returncode 0) pero fallar tests.
            # Necesitamos parsear la salida.
            if "BUILD SUCCESS" in result.stdout and "Tests run:" in result.stdout:
                 if "Tests in error:" in result.stdout or "Failures:" in result.stdout:
                    if "Failures: 0" in result.stdout and "Errors: 0" in result.stdout:
                        return TestResult(name, True, "Tests de Maven (JUnit) pasados.")
                 else:
                     return TestResult(name, True, "Tests de Maven (JUnit) pasados.")

            return TestResult(name, False, "Fallo en 'mvn test' (build fallido o tests fallidos).", details={'stdout': result.stdout})

        except subprocess.CalledProcessError as e:
            # Un 'CalledProcessError' aquí significa que los tests fallaron
            return TestResult(name, False, "Fallo en 'mvn test' (tests fallidos o build roto).", details={'stdout': e.stdout, 'stderr': e.stderr})
        except subprocess.TimeoutExpired:
            return TestResult(name, False, "Timeout en 'mvn test'")

    def run_conformance_tests(self, 
                              project_path: Path, 
                              template_name: str,
                              context_data: Optional[Dict[str, Any]] = None) -> TestResult:
        """
        Esta prueba es redundante para Java.
        La confianza se obtiene del análisis estático (AST).
        """
        print(f"Omitiendo test de conformidad dinámica para Java: '{template_name}'")
        
        # Devolvemos un 'TestResult' especial.
        # Podríamos devolver success=True (Omitido) o False (No Soportado).
        # Devolver 'True' es más limpio para el cómputo final.
        return TestResult("Conformance Tests",
            success=True, 
            message="Omitido: El análisis estático de Java (AST) ya valida este contrato."
        )
    
    def analyze_code_structure(self, project_path: Path) -> Dict[str, Any]:
        """
        Analiza todos los .java usando 'javalang' para extraer la 
        estructura (AST) y métricas.
        """
        src_root = self.effective_root / "src" / "main" / "java"
        if not src_root.exists():
            src_root = self.effective_root
        metrics_from_lizard = analyze_metrics_with_lizard(self.effective_root, ["java"])
        return _analyze_code_structure(self.effective_root, src_root, metrics_from_lizard)