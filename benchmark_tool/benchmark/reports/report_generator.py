from typing import List
from pathlib import Path
from benchmark.core.results import TestResult
from .base_formatter import ReportFormatter # Importa la interfaz

class ReportGenerator:
    """
    Prepara los datos del informe y usa una 'Estrategia' de 
    formato (Formatter) para generar el archivo de salida.
    """
    
    def __init__(self, project_name: str, results: List[TestResult]):
        self.project_name = project_name
        self.results = results

    def _build_report_data(self) -> dict:
        """
        Crea el diccionario de datos universal que 
        cualquier formateador puede usar.
        """
        total_tests = len(self.results)
        tests_passed = sum(1 for res in self.results if res.success)
        tests_failed = total_tests - tests_passed
        success_rate = (tests_passed / total_tests * 100) if total_tests > 0 else 0

        # Convierte los objetos TestResult a dicts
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

    def generate(self, formatter: ReportFormatter, output_path: Path):
        """
        Genera el informe usando la estrategia de formato proporcionada.
        """
        print(f"Generando informe ({output_path.suffix})...")
        
        # 1. Prepara los datos
        report_data = self._build_report_data()
        
        # 2. Delega el formato a la estrategia
        content = formatter.format(report_data)
        
        # 3. Escribe el fichero
        output_path.write_text(content, encoding="utf-8")
        print(f"Informe generado en: {output_path}")