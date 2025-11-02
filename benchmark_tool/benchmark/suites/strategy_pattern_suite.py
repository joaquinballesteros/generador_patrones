from benchmark.tests.structural_tests import (
    CompilationTest, 
    ClassExistsTest, 
    ClassInheritsTest,
    FieldExistsTest, 
    MethodExistsTest, 
    FieldTypeTest,
    InterfaceContractTest,
    CodeMetricsTest
)
from benchmark.tests import BenchmarkTest
from benchmark.tests.behavioral_tests import UnitTestsPassTest, ConformanceTest


def get_suite() -> list[BenchmarkTest]:
    """Create and return the full set of tests to validate the Strategy Pattern."""

    CONTEXT_CLASS = "ExpressionTree"
    INTERFACE_CLASS = "EvaluationStrategy"
    CONCRETE_CLASS_1 = "InOrderEvaluation"
    CONCRETE_CLASS_2 = "PostOrderEvaluation"
    
    FIELD_NAME = "_strategy"
    SETTER_METHOD = "setStrategy"
    EXEC_METHOD = "evaluate" # El método del contexto
    INTERFACE_METHOD = "evaluate" # El método de la interfaz

    return [
        # --- Prueba 1: Compilación ---
        CodeMetricsTest(),
        CompilationTest(),
        
        # --- Pruebas 2: Existencia de Clases Clave ---
        ClassExistsTest(CONTEXT_CLASS),          # El Contexto
        ClassExistsTest(INTERFACE_CLASS),        # La Interfaz/Estrategia Base
        ClassExistsTest(CONCRETE_CLASS_1),       # Estrategia Concreta 1
        ClassExistsTest(CONCRETE_CLASS_2),       # Estrategia Concreta 2
        ClassExistsTest("Strategy", required=False),  # Anti-pattern: No debe existir una clase "Strategy"
        
        # --- Pruebas 3: Herencia (Relación "Es Un") ---
        ClassInheritsTest(
            child_class=CONCRETE_CLASS_1, 
            parent_class=INTERFACE_CLASS
        ),
        ClassInheritsTest(
            child_class=CONCRETE_CLASS_2, 
            parent_class=INTERFACE_CLASS
        ),

        # --- Pruebas 4: Composición (Relación "Tiene Un") ---
        # El Contexto debe tener un campo para la estrategia
        FieldExistsTest(
            class_name=CONTEXT_CLASS, 
            field_name=FIELD_NAME
        ),
        # Ese campo debe ser del tipo correcto (o subtipo)
        FieldTypeTest(
            class_name=CONTEXT_CLASS, 
            field_name=FIELD_NAME,
            expected_type=INTERFACE_CLASS
        ),

        # --- Pruebas 5: Interfaz (Métodos Requeridos) ---
        # El Contexto debe tener un método para cambiar la estrategia
        MethodExistsTest(
            class_name=CONTEXT_CLASS, 
            method_name=SETTER_METHOD
        ),
        MethodExistsTest(
            class_name=CONTEXT_CLASS, 
            method_name="set_strategy"
        ),
        # Método que delega la ejecución a la estrategia
        MethodExistsTest(
            class_name=CONTEXT_CLASS, 
            method_name=EXEC_METHOD
        ),
        # La Interfaz de Estrategia debe definir el método de ejecución
        MethodExistsTest(
            class_name=INTERFACE_CLASS, 
            method_name=INTERFACE_METHOD
        ),

        # Prueba de contrato de interfaz: las clases concretas deben respetar la firma
        InterfaceContractTest(
            interface_class=INTERFACE_CLASS,
            interface_method=INTERFACE_METHOD
        ),

        # --- Prueba 6: Comportamiento (Tests Unitarios) ---
        # Finalmente, ejecutar los tests del propio proyecto
        UnitTestsPassTest(),

        # --- ¡TEST DE CONFORMIDAD ACTUALIZADO! ---
        # Pasamos los "roles" y los "nombres" que esperamos.
        ConformanceTest(
            template_name="strategy_conformance.py.jinja",
            class_roles={
                "context": CONTEXT_CLASS,
                "interface": INTERFACE_CLASS,
                "concrete_1": CONCRETE_CLASS_1,
                "concrete_2": CONCRETE_CLASS_2,
            },
            method_roles={
                "context_setter": SETTER_METHOD,
                "context_exec": EXEC_METHOD,
                "interface_exec": INTERFACE_METHOD
            }
        )
    ]