import sys
import argparse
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


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Exec Executes the design pattern benchmark on a .zip project.")
    parser.add_argument("project_path", type=str, help="Path to the .zip project file to analyze.")
    parser.add_argument("pattern", type=str, help="Name of the design pattern to verify (e.g., 'strategy', 'singleton').")
    args = parser.parse_args()

    project_file = Path(args.project_path)
    if not project_file.exists():
        print(f"Error: File not found...", file=sys.stderr)
        sys.exit(1)

    try:
        tests_suite = get_suite_by_name(args.pattern)
    except ValueError as e:
        print(f"Error: {e}", file=sys.stderr)
        sys.exit(1)
    except ModuleNotFoundError:
        print(f"Error: Could not load the suite. Check 'suites/__init__.py'", file=sys.stderr)
        sys.exit(1)

    print(f"ℹ️  Starting benchmark for '{project_file.name}' (Pattern: {args.pattern})...")
    runner = BenchmarkRunner()
    final_results = runner.run_suite(project_file, tests_suite)
    print(f"➡️  Benchmark completed.")

    print("\n📈 Final Results:")
    for i, res in enumerate(final_results, 0):
        print(f"🧪 Test {i}: {res}")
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
    print("\n📋 Generating reports...")
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)

    generator = ReportGenerator(project_name=project_file.name, results=final_results)

    # 1. Generate Markdown
    md_path = report_dir / f"{project_file.stem}_report.md"
    generator.generate(MarkdownFormatter(), md_path)

    # 2. Generate JSON
    json_path = report_dir / f"{project_file.stem}_report.json"
    generator.generate(JsonFormatter(), json_path)

    # 3. Generate HTML
    html_path = report_dir / f"{project_file.stem}_report.html"
    generator.generate(HtmlFormatter(), html_path)

    # 4. Generate CSV
    csv_path = report_dir / f"{project_file.stem}_report.csv"
    generator.generate(CsvFormatter(), csv_path)