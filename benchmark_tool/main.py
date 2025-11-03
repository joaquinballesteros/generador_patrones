import sys
import argparse
import json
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
    parser.add_argument("mapping_file", type=str, help="Path to the .json file that maps the roles of the pattern.")
    args = parser.parse_args()

    project_file = Path(args.project_path)
    if not project_file.exists():
        print(f"Error: File not found...", file=sys.stderr)
        sys.exit(1)

    # Validate and load mapping file
    mapping_path = Path(args.mapping_file)
    if not mapping_path.exists():
        print(f"Error: Mapping file not found at '{mapping_path}'", file=sys.stderr)
        sys.exit(1)
    try:
        with open(mapping_path, 'r') as f:
            mapping_data = json.load(f)
    except json.JSONDecodeError:
        print(f"Error: Mapping file '{mapping_path}' is not a valid JSON.", file=sys.stderr)
        sys.exit(1)

    # Extract pattern name and roles from mapping data
    try:
        pattern_name = mapping_data["pattern"]
        mapping_roles = mapping_data["roles"]
    except KeyError as e:
        print(f"Error: Mapping file must contain 'pattern' and 'roles' keys. Missing: {e}", file=sys.stderr)
        sys.exit(1)
    
    # Load the appropriate test suite
    try:
        tests_suite = get_suite_by_name(pattern_name, mapping_roles)
    except (ValueError, KeyError) as e:
        print(f"Error building the suite: {e}", file=sys.stderr)
        sys.exit(1)

    # Execute the benchmark
    print(f"ℹ️  Starting benchmark for '{project_file.name}' (Pattern: {pattern_name})...")
    runner = BenchmarkRunner()
    final_results = runner.run_suite(project_file, tests_suite)
    print(f"➡️  Benchmark completed.")

    # Display results summary
    print("\n📈 Final Results:")
    if final_results is None:
        final_results = []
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
    
    # Generate reports
    print("\n📋 Generating reports...")
    report_dir = Path("reports")
    report_dir.mkdir(exist_ok=True)
    report_name_base = f"{project_file.stem}_{pattern_name}"

    generator = ReportGenerator(project_name=project_file.name, results=final_results)

    # Generate Markdown
    md_path = report_dir / f"{report_name_base}_report.md"
    generator.generate(MarkdownFormatter(), md_path)

    # Generate JSON
    json_path = report_dir / f"{report_name_base}_report.json"
    generator.generate(JsonFormatter(), json_path)

    # Generate HTML
    html_path = report_dir / f"{report_name_base}_report.html"
    generator.generate(HtmlFormatter(), html_path)

    # Generate CSV
    csv_path = report_dir / f"{report_name_base}_report.csv"
    generator.generate(CsvFormatter(), csv_path)