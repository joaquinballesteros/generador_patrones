from pathlib import Path
from benchmark.benchmark_runner import BenchmarkRunner
from benchmark.tests.structural_tests import (
    CompilationTest,
    ClassExistsTest,
    ClassInheritsTest
)
# Importaríamos más pruebas aquí
# from benchmark.tests.structural_tests import ClassExistsTest

# 1. Definimos las pruebas que queremos ejecutar
#    (Esto vendría de 'strategy_pattern_suite.py' en el futuro)
strategy_suite = [
    CompilationTest(),
    ClassExistsTest("ExpressionTree"),      # El "Contexto"
    ClassExistsTest("EvaluationStrategy"),  # La "Estrategia" (interfaz)
    ClassExistsTest("InOrderEvaluation"), # Estrategia Concreta 1
    ClassExistsTest("PostOrderEvaluation"),     # Estrategia Concreta 2

    # Ejemplo de cómo probar que algo NO existe (anti-pattern)
    ClassExistsTest("Strategy", required=False),

    ClassInheritsTest(child_class="InOrderEvaluation", parent_class="EvaluationStrategy"),
    ClassInheritsTest(child_class="PostOrderEvaluation", parent_class="EvaluationStrategy"),
    
    # También podemos probar que el Contexto NO hereda (si quisiéramos)
    ClassInheritsTest(child_class="ExpressionTree", parent_class="EvaluationStrategy")
]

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
    final_results = runner.run_suite(project_file, strategy_suite)
    
    print("\n=== Resultados Finales ===")
    for res in final_results:
        print(res)