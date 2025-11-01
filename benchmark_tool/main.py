from pathlib import Path
from benchmark.benchmark_runner import BenchmarkRunner

from benchmark.suites.strategy_pattern_suite import get_suite
from benchmark.reports import (
    ReportGenerator, 
    MarkdownFormatter, 
    JsonFormatter,
    HtmlFormatter,
    CsvFormatter
)

# 2. Definimos el proyecto que queremos probar
project_file = Path("project_zips/strategy_python_v1.zip")


# 3. Creamos el Runner y ejecutamos
if __name__ == "__main__":
    
    # --- Simulación de setup (crear el proyecto falso) ---
    # fake_project_dir = Path(project_file.stem)
    # fake_project_dir.mkdir(exist_ok=True)
    # (fake_project_dir / "requirements.txt").touch()
    # (fake_project_dir / "main.py").write_text("print('Hello World')\n# Sintaxis válida")
    # --- Fin de la simulación ---
    
    
    runner = BenchmarkRunner()
    suite_de_pruebas = get_suite()
    final_results = runner.run_suite(project_file, suite_de_pruebas)

    print("\n=== Resultados Finales ===")
    for i, res in enumerate(final_results, 0):
        print(f"Test {i}: {res}")
        # if not res.success and res.details:
        #     print("    --- DETALLES DEL FALLO ---")
        #     stdout = res.details.get('stdout')
        #     stderr = res.details.get('stderr')
        #     if stdout:
        #         print(f"    [STDOUT]:\n{stdout}\n")
        #     if stderr:
        #         print(f"    [STDERR]:\n{stderr}\n")
        #     print("    --- FIN DE DETALLES ---")
    # --- ¡Generación de Informes! ---
    print("\nGenerando informes...")
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)
    
    generator = ReportGenerator(project_name=project_file.name, results=final_results)

    # 1. Genera Markdown
    md_path = report_dir / f"{project_file.stem}_report.md"
    generator.generate(MarkdownFormatter(), md_path)

    # 2. Genera JSON
    json_path = report_dir / f"{project_file.stem}_report.json"
    generator.generate(JsonFormatter(), json_path)
    
    # 3. Genera HTML
    html_path = report_dir / f"{project_file.stem}_report.html"
    generator.generate(HtmlFormatter(), html_path)
    
    # 4. Genera CSV
    csv_path = report_dir / f"{project_file.stem}_report.csv"
    generator.generate(CsvFormatter(), csv_path)