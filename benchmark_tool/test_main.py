from pathlib import Path

from benchmark.benchmark_runner import BenchmarkRunner
from benchmark.suites import get_suite_by_name

from benchmark.reports import (
    ReportGenerator, 
    MarkdownFormatter, 
    JsonFormatter,
    HtmlFormatter,
    CsvFormatter
)


PROJECT_FILE = Path("project_zips/strategy_python_v1.zip")
DESIGN_PATTERN = "strategy"


if __name__ == "__main__":
    runner = BenchmarkRunner()
    tests_suite = get_suite_by_name(DESIGN_PATTERN)
    final_results = runner.run_suite(PROJECT_FILE, tests_suite)

    print("\n=== Final Results ===")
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
    print("\nGenerating reports...")
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)

    generator = ReportGenerator(project_name=PROJECT_FILE.name, results=final_results)

    # 1. Genera Markdown
    md_path = report_dir / f"{PROJECT_FILE.stem}_report.md"
    generator.generate(MarkdownFormatter(), md_path)

    # 2. Genera JSON
    json_path = report_dir / f"{PROJECT_FILE.stem}_report.json"
    generator.generate(JsonFormatter(), json_path)
    
    # 3. Genera HTML
    html_path = report_dir / f"{PROJECT_FILE.stem}_report.html"
    generator.generate(HtmlFormatter(), html_path)
    
    # 4. Genera CSV
    csv_path = report_dir / f"{PROJECT_FILE.stem}_report.csv"
    generator.generate(CsvFormatter(), csv_path)