import sys
import csv
import json
import argparse
from pathlib import Path
from typing import List, Dict, Any

# --- Importar los componentes clave de tu benchmark ---
try:
    from benchmark.benchmark_runner import BenchmarkRunner
    from benchmark.suites import get_suite_by_name
    from benchmark.core.results import TestResult
except ImportError:
    print("Error: No se pudieron importar los módulos del benchmark.", file=sys.stderr)
    print("Asegúrate de que este script esté en el directorio raíz", file=sys.stderr)
    sys.exit(1)


def process_results(results: List[TestResult]) -> Dict[str, Any]:
    """
    Analiza la lista de resultados del benchmark y la resume
    en las estadísticas clave que queremos para el CSV.
    (Esta función no necesita cambios)
    """
    print(f'Results: {len(results)}')
    stats = {
        'compilation_passed': False,
        'setup_passed': False,
        'structural_passed': 0,
        'structural_total': 0,
        'loc_code': 0,
        'average_complexity': 0.0,
        'total_classes': 0,
        'comment_loc': 0,
    }

    NON_STRUCTURAL_TESTS = [
        "Setup",
        "Compilation test",
        "Metrics: Complexity and Size",
        "Conformance test" 
    ]

    for res in results:
        if res.test_name == "Setup":
            stats['setup_passed'] = res.success

        elif res.test_name == "Compilation test":
            stats['compilation_passed'] = res.success
        
        elif res.test_name == "Metrics: Complexity and Size":
            if res.success and res.details:
                stats['loc_code'] = res.details.get('code_loc', 0)
                stats['average_complexity'] = res.details.get('average_complexity', 0)
                stats['total_classes'] = res.details.get('total_classes', 0)
                stats['comment_loc'] = res.details.get('comment_loc', 0)
        
        elif res.test_name not in NON_STRUCTURAL_TESTS:
            stats['structural_total'] += 1
            if res.success:
                stats['structural_passed'] += 1

    if stats['structural_total'] > 0:
        stats['pass_rate_percent'] = (stats['structural_passed'] / stats['structural_total']) * 100
    else:
        stats['pass_rate_percent'] = 0.0

    return stats


def main():
    parser = argparse.ArgumentParser(description="Script de evaluación en lote para el benchmark de patrones.")
    parser.add_argument("projects_dir", type=Path, help="Directorio que contiene todos los proyectos .zip a analizar.")
    parser.add_argument("mappings_dir", type=Path, help="Directorio que contiene los ficheros .json de mapeo correspondientes.")
    parser.add_argument("-o", "--output", type=Path, default="benchmark_summary.csv", help="Fichero CSV de salida para guardar las estadísticas.")
    args = parser.parse_args()

    # Validate paths
    if not args.projects_dir.is_dir():
        print(f"Error: Project path '{args.projects_dir}' does not exist.", file=sys.stderr)
        sys.exit(1)
    if not args.mappings_dir.is_dir():
        print(f"Error: Mapping directory '{args.mappings_dir}' does not exist.", file=sys.stderr)
        sys.exit(1)

    # CSV Header
    csv_header = [
        "provider",
        "llm",
        "pattern",
        "language",
        "project_name",
        "setup_passed",
        "compilation_passed",
        "structural_tests_passed",
        "structural_tests_total",
        "structural_pass_rate_percent",
        "loc_code",
        "comment_loc",
        "total_classes",
        "average_complexity"
    ]

    print(f"Iniciando evaluación en lote. Resultados en: {args.output}")

    try:
        with open(args.output, 'w', newline='', encoding='utf-8') as f:
            writer = csv.DictWriter(f, fieldnames=csv_header)
            writer.writeheader()

            # --- 2. Iterar sobre todos los proyectos .zip ---
            for project_zip in args.projects_dir.rglob("*.zip"):
                print(f"\n--- Procesando: {project_zip.name} ---")

                # --- 3. Parsear el nombre del fichero ---
                project_stem = project_zip.stem
                try:
                    parts = project_stem.split('_')
                    if len(parts) < 4:
                        raise ValueError(f"El nombre del fichero no tiene 4 partes: {project_stem}")
                    
                    provider = parts[0]
                    llm = parts[1]
                    pattern_name = parts[2]  # Ej: "Strategy"
                    language = parts[3]    # Ej: "Java"
                
                except Exception as e:
                    print(f"ADVERTENCIA: No se pudo parsear el nombre '{project_zip.name}': {e}. Saltando.")
                    continue

                # --- 4. Encontrar el fichero de mapeo basado en el PATRÓN ---
                # (Asume que el mapeo se llama 'strategy_map.json', 'singleton_map.json', etc.)
                mapping_name = f"{pattern_name.lower()}_map.json"
                mapping_file = args.mappings_dir / mapping_name
                
                if not mapping_file.exists():
                    print(f"ADVERTENCIA: No se encontró mapeo para '{pattern_name}' en '{mapping_file}'. Saltando.")
                    continue

                # --- 5. Cargar el mapeo y la suite ---
                try:
                    with open(mapping_file, 'r') as map_f:
                        mapping_data = json.load(map_f)
                    
                    # Verificación de seguridad
                    if mapping_data.get("pattern").lower() != pattern_name.lower():
                        print(f"ADVERTENCIA: Desajuste de patrón. Fichero dice '{pattern_name}', JSON dice '{mapping_data.get('pattern')}'. Saltando.")
                        continue
                        
                    mapping_roles = mapping_data["roles"]
                    suite = get_suite_by_name(pattern_name, mapping_roles)
                
                except Exception as e:
                    print(f"Error al cargar mapeo o suite para '{pattern_name}': {e}. Saltando.")
                    continue
                
                # --- 6. Ejecutar el benchmark ---
                runner = BenchmarkRunner()
                results = runner.run_suite(project_zip, suite)
                
                # --- 7. Procesar los resultados ---
                stats = process_results(results)

                # --- 8. Escribir la fila en el CSV (con los nuevos datos) ---
                row_data = {
                    "provider": provider,
                    "llm": llm,
                    "pattern": pattern_name,
                    "language": language,
                    "project_name": project_zip.name,
                    "setup_passed": stats['setup_passed'],
                    "compilation_passed": stats['compilation_passed'],
                    "structural_tests_passed": stats['structural_passed'],
                    "structural_tests_total": stats['structural_total'],
                    "structural_pass_rate_percent": f"{stats['pass_rate_percent']:.2f}",
                    "loc_code": stats['loc_code'],
                    "comment_loc": stats['comment_loc'],
                    "total_classes": stats['total_classes'],
                    "average_complexity": f"{stats['average_complexity']:.2f}"
                }
                writer.writerow(row_data)
                print(f"Resultados para '{project_zip.name}' guardados.")

    except IOError as e:
        print(f"Error al escribir en el CSV '{args.output}': {e}", file=sys.stderr)
    except Exception as e:
        print(f"Ha ocurrido un error inesperado: {e}", file=sys.stderr)

    print("\n¡Evaluación en lote completada!")


if __name__ == "__main__":
    main()