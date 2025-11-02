from benchmark.tests.structural_tests import (
    CompilationTest, 
    ClassExistsTest, 
    MethodExistsTest, 
    FieldExistsTest, # ¡Usaremos este!
    CodeMetricsTest
)
from benchmark.tests import BenchmarkTest
from benchmark.tests.behavioral_tests import ConformanceTest 


def get_suite() -> list[BenchmarkTest]:
    """Builds and returns the list of tests to validate the Singleton Pattern."""
    
    # --- Definición de Nombres (La "Fuente de la Verdad") ---
    # Asumimos que la clase se llama así (o la que tú quieras probar)
    SINGLETON_CLASS = "DatabaseConnection" 
    
    # Asumimos que el método de acceso se llama así
    STATIC_METHOD = "get_instance"
    
    # Asumimos que el campo de instancia se llama así
    INSTANCE_FIELD = "_instance" # O "__instance" si es privado

    return [
        # --- Pruebas de Métricas y Compilación ---
        CodeMetricsTest(),
        CompilationTest(),
        
        # --- Pruebas Estructurales (Las Reglas del Singleton) ---
        
        # 1. Debe existir la clase
        ClassExistsTest(SINGLETON_CLASS),
        
        # 2. Debe tener el campo estático para guardar la instancia
        FieldExistsTest(SINGLETON_CLASS, INSTANCE_FIELD),
        
        # 3. Debe tener el método estático para obtener la instancia
        MethodExistsTest(SINGLETON_CLASS, STATIC_METHOD),
        
        # (Omitimos InterfaceContractTest, no aplica aquí)
        
        # --- Prueba de Conformidad (El Comportamiento) ---
        ConformanceTest(
            template_name="singleton_conformance.py.j2", # <-- ¡La nueva plantilla!
            
            # Definimos los "roles" para la plantilla Jinja
            class_roles={
                "singleton": SINGLETON_CLASS
            },
            method_roles={
                "static_method": STATIC_METHOD
            }
        )
    ]