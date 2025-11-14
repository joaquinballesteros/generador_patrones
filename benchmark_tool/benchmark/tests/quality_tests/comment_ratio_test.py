from pathlib import Path
from typing import Dict, Any

from benchmark.core import TestResult
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class CommentRatioTest(BenchmarkTest):
    """
    Test de Calidad: Verifica que el ratio de comentarios
    vs. código esté por encima de un umbral mínimo.
    """
    
    def __init__(self, min_ratio_percent: int = 10):
        """
        :param min_ratio_percent: El porcentaje mínimo de comentarios.
                                  (ej: 10 para un 10%)
        """
        self.min_ratio_percent = min_ratio_percent
        self.min_ratio = min_ratio_percent / 100.0
        super().__init__(name=f"Calidad: Ratio de Comentarios >= {min_ratio_percent}%")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: Dict[str, Any]) -> TestResult:
        
        metrics = metadata.get("metrics", {})
        
        comment_loc = metrics.get("comment_loc", 0)
        code_loc = metrics.get("code_loc", 0)
        
        if code_loc == 0:
            # Evitar división por cero si el proyecto está vacío
            return TestResult(self.name, True, "OK. No se encontró código (0 LOC).")

        ratio = comment_loc / code_loc
        
        if ratio >= self.min_ratio:
            msg = f"OK. Ratio de comentarios: {ratio*100:.1f}% (Mínimo: {self.min_ratio_percent}%)"
            return TestResult(self.name, True, msg)
        else:
            msg = f"FALLO. Ratio de comentarios bajo: {ratio*100:.1f}%. "
            msg += f"(Mínimo esperado: {self.min_ratio_percent}%)"
            return TestResult(self.name, False, msg)