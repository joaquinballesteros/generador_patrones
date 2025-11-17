import sys
import csv
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any

try:
    from benchmark.benchmark_runner import BenchmarkRunner
    from benchmark.suites import get_suite_by_name
    from benchmark.core.results import TestResult
except ImportError:
    print("Error: No se pudieron importar los módulos del benchmark.", file=sys.stderr)
    sys.exit(1)


from benchmark.reports import (
    ReportGenerator, 
    MarkdownFormatter, 
    JsonFormatter,
    HtmlFormatter,
    CsvFormatter
)


def _calculate_pass_rate(passed: int, total: int) -> float:
    """Helper para calcular el porcentaje de éxito de forma segura."""
    if total == 0:
        return 0.0
    return (passed / total) * 100


def generate_reports(project_file: Path, 
                     pattern_name: str, 
                     final_results: List[TestResult]) -> None:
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


def process_results(results: List[TestResult]) -> Dict[str, Any]:
    """
    Analiza la lista de resultados y los clasifica por tipo
    usando el 'module_path' de cada test.
    """
    stats = {
        'setup_passed': False,
        'compilation_passed': False,
        'metrics': {},
        
        'structural_passed': 0, 'structural_total': 0,
        'quality_passed': 0,    'quality_total': 0,
        'behavioral_passed': 0, 'behavioral_total': 0,
    }

    for res in results:
        test_name = res.test_name
        module_path = res.module_path # ej: "benchmark.tests.quality_tests..."
        
        # 1. Tests de Infraestructura (por nombre)
        if test_name == "Setup":
            stats['setup_passed'] = res.success
        elif test_name == "Compilation test":
            stats['compilation_passed'] = res.success
        
        # 2. Clasificación por Módulo
        elif "quality_tests" in module_path:
            # Si es el test de métricas (que asumimos moviste)
            if test_name.startswith("Metrics:"):
                if res.success and res.details:
                    stats['metrics'] = res.details
            # Si es cualquier otro test de calidad
            else:
                stats['quality_total'] += 1
                if res.success:
                    stats['quality_passed'] += 1
                    
        elif "behavioral_tests" in module_path:
            stats['behavioral_total'] += 1
            if res.success:
                stats['behavioral_passed'] += 1
                
        elif "structural_tests" in module_path:
            stats['structural_total'] += 1
            if res.success:
                stats['structural_passed'] += 1
        
        # (Cualquier otro test no clasificado se ignora)

    # Calcular porcentajes
    stats['structural_pass_rate'] = _calculate_pass_rate(
        stats['structural_passed'], stats['structural_total']
    )
    stats['quality_pass_rate'] = _calculate_pass_rate(
        stats['quality_passed'], stats['quality_total']
    )
    stats['behavioral_pass_rate'] = _calculate_pass_rate(
        stats['behavioral_passed'], stats['behavioral_total']
    )
    
    return stats


def _process_project_row(project_zip: Path, 
                         mappings_dir: Path, 
                         runner: BenchmarkRunner) -> Dict[str, Any]:
    """
    Procesa un único proyecto .zip y devuelve un diccionario
    listo para ser escrito en el CSV.
    """
    print(f"\n--- Procesando: {project_zip.name} ---")
    
    # 1. Parsear nombre
    project_stem = project_zip.stem
    try:
        parts = project_stem.split('_')
        provider, llm, pattern_name, language = parts[0], parts[1], parts[2], parts[3]
    except Exception as e:
        print(f"ADVERTENCIA: No se pudo parsear el nombre '{project_zip.name}': {e}. Saltando.")
        return None

    # 2. Cargar Mapeo y Suite
    mapping_name = f"{pattern_name.lower()}_map.json"
    mapping_file = mappings_dir / mapping_name
    if not mapping_file.exists():
        print(f"ADVERTENCIA: No se encontró mapeo para '{pattern_name}' en '{mapping_file}'. Saltando.")
        return None
    try:
        with open(mapping_file, 'r') as map_f:
            mapping_data = json.load(map_f)
        suite = get_suite_by_name(pattern_name, mapping_data["roles"])
    except Exception as e:
        print(f"Error al cargar mapeo o suite para '{pattern_name}': {e}. Saltando.")
        return None
    
    # 3. Ejecutar y Procesar
    results = runner.run_suite(project_zip, suite)
    stats = process_results(results)
    metrics = stats.get('metrics', {})

    # 4. Construir fila
    row_data = {
        "provider": provider, "llm": llm, "pattern": pattern_name,
        "language": language, "project_name": project_zip.name,
        
        "setup_passed": stats['setup_passed'],
        "compilation_passed": stats['compilation_passed'],
        
        "structural_tests_passed": stats['structural_passed'],
        "structural_tests_total": stats['structural_total'],
        "structural_pass_rate": f"{stats['structural_pass_rate']:.2f}",
        
        "quality_tests_passed": stats['quality_passed'],
        "quality_tests_total": stats['quality_total'],
        "quality_pass_rate": f"{stats['quality_pass_rate']:.2f}",
        
        "behavioral_tests_passed": stats['behavioral_passed'],
        "behavioral_tests_total": stats['behavioral_total'],
        "behavioral_pass_rate": f"{stats['behavioral_pass_rate']:.2f}",
        
        # Métricas Clave
        "loc_code": metrics.get('code_loc', 0),
        "comment_loc": metrics.get('comment_loc', 0),
        "total_classes": metrics.get('total_classes', 0),
        "average_complexity": f"{metrics.get('average_complexity', 0):.2f}",
        "max_complexity": metrics.get('max_complexity', 0),
        "max_parameters": metrics.get('max_parameters', 0),
    }
    print(f"Resultados para '{project_zip.name}' guardados.")
    generate_reports(project_zip, pattern_name, results)
    return row_data


def main():
    parser = argparse.ArgumentParser(description="Script de evaluación en lote para el benchmark de patrones.")
    parser.add_argument("projects_dir", type=Path, help="Directorio que contiene todos los proyectos .zip a analizar.")
    parser.add_argument("mappings_dir", type=Path, help="Directorio que contiene los ficheros .json de mapeo correspondientes.")
    parser.add_argument("-o", "--output", type=Path, default="benchmark_summary.csv", help="Fichero CSV de salida para guardar las estadísticas.")
    args = parser.parse_args()

    if not args.projects_dir.is_dir(): ...
    if not args.mappings_dir.is_dir(): ...

    # --- Cabecera CSV actualizada ---
    csv_header = [
        "provider", "llm", "pattern", "language", "project_name",
        "setup_passed", "compilation_passed",
        
        "structural_tests_passed", "structural_tests_total", "structural_pass_rate",
        "quality_tests_passed", "quality_tests_total", "quality_pass_rate",
        "behavioral_tests_passed", "behavioral_tests_total", "behavioral_pass_rate",
        
        "loc_code", "comment_loc", "total_classes", "average_complexity",
        "max_complexity", "max_parameters"
    ]

    print(f"Iniciando evaluación en lote. Resultados en: {args.output}")

    try:
        with open(args.output, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=csv_header)
            writer.writeheader()

            for project_zip in args.projects_dir.rglob("*.zip"):
                runner = BenchmarkRunner()
                row_data = _process_project_row(
                    project_zip, 
                    args.mappings_dir, 
                    runner
                )
                if row_data:
                    writer.writerow(row_data)

    except IOError as e:
        print(f"Error al escribir en el CSV '{args.output}': {e}", file=sys.stderr)
    except Exception as e:
        print(f"Ha ocurrido un error inesperado: {e}", file=sys.stderr)

    print("\n¡Evaluación en lote completada!")


if __name__ == "__main__":
    main()