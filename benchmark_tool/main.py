from pathlib import Path
from benchmark.benchmark_runner import BenchmarkRunner
from benchmark.tests.structural_tests import (
    CompilationTest,
    ClassExistsTest,
    ClassInheritsTest,
    FieldExistsTest,
    MethodExistsTest,
    FieldTypeTest
)
# Importaríamos más pruebas aquí
# from benchmark.tests.structural_tests import ClassExistsTest

# 1. Definimos las pruebas que queremos ejecutar
#    (Esto vendría de 'strategy_pattern_suite.py' en el futuro)
strategy_suite = [
    CompilationTest(),
    # 1. Existencia de Clases
    ClassExistsTest("ExpressionTree"),      # El "Contexto"
    ClassExistsTest("EvaluationStrategy"),  # La "Estrategia" (interfaz)
    ClassExistsTest("InOrderEvaluation"), # Estrategia Concreta 1
    ClassExistsTest("PostOrderEvaluation"),     # Estrategia Concreta 2

    # Ejemplo de cómo probar que algo NO existe (anti-pattern)
    ClassExistsTest("Strategy", required=False),

    # 2. Herencia (Implementación de Interfaz)
    ClassInheritsTest(child_class="InOrderEvaluation", parent_class="EvaluationStrategy"),
    ClassInheritsTest(child_class="PostOrderEvaluation", parent_class="EvaluationStrategy"),
    
    # También podemos probar que el Contexto NO hereda (si quisiéramos)
    ClassInheritsTest(child_class="ExpressionTree", parent_class="EvaluationStrategy"),

    # 3. Composición (El Contexto TIENE-UNA Estrategia)
    # Buscamos el atributo '_strategy'. El guion bajo es una convención común.
    FieldExistsTest(class_name="ExpressionTree", field_name="_strategy"),

    # 4. Interfaz (Métodos requeridos)
    # El método para cambiar la estrategia
    MethodExistsTest(class_name="ExpressionTree", method_name="setStrategy"),
    MethodExistsTest(class_name="ExpressionTree", method_name="set_strategy"),
    # El método que delega la ejecución
    MethodExistsTest(class_name="ExpressionTree", method_name="evaluate"),
    # El método de la interfaz que deben implementar las estrategias
    MethodExistsTest(class_name="EvaluationStrategy", method_name="evaluate"),

    # 5. Tipo de Campo (El campo '_strategy' debe ser del tipo 'EvaluationStrategy')
    FieldTypeTest(
        class_name="ExpressionTree", 
        field_name="_strategy", 
        expected_type="EvaluationStrategy"
    )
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