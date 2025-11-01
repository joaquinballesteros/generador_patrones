from pathlib import Path
from benchmark.benchmark_runner import BenchmarkRunner

from benchmark.suites.strategy_pattern_suite import get_suite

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