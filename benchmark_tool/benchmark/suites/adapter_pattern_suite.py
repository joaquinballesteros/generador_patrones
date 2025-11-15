from benchmark.tests.infrastructure_tests import CompilationTest
from benchmark.tests.structural_tests import (
    ClassExistsTest, 
    ClassInheritsTest,
    FieldExistsTest, 
    MethodExistsTest, 
    FieldTypeTest,
    InterfaceContractTest
)
from benchmark.tests.quality_tests import (
    MaxComplexityTest, 
    MaxParametersTest,
    CommentRatioTest,
    AverageComplexityTest,
    AverageFunctionLengthTest,
    AverageMethodsPerClassTest,
    ComplexMethodsCountTest,
    CodeMetricsTest
)
from benchmark.tests import BenchmarkTest
from benchmark.tests.behavioral_tests import UnitTestsPassTest, ConformanceTest
from benchmark.suites import BaseSuiteBuilder


class AdapterSuiteBuilder(BaseSuiteBuilder):
    """Create the full set of tests to validate the Adapter Pattern."""

    def build_suite(self) -> list[BenchmarkTest]:
        """Build the benchmark test suite dynamically."""
        try:
            # Extract Roles from mapping data
            classes = self.mapping_data["classes"]
            methods = self.mapping_data["methods"]
            fields = self.mapping_data["fields"]
            
            # Roles del Patrón Adapter
            TARGET_INTERFACE = classes["target_interface"]  # App
            ADAPTEE_CLASS = classes["adaptee_class"]        # ThirdPartyService
            ADAPTER_CLASS = classes["adapter_class"]        # Adapter
            
            # Métodos y Campos Clave
            TARGET_METHODS = methods["target_methods"]        # methods of the interface
            ADAPTER_FIELD = fields["adapter_adaptee_field"]  # Campo del Adaptee dentro del Adapter
            
        except KeyError as e:
            raise KeyError(f"The mapping file is missing a required key: {e}")

        # Build the Test List
        self.suite = [
            CompilationTest(),
            CodeMetricsTest(),
            # 1. Existencia de los 3 Componentes Clave
            ClassExistsTest(TARGET_INTERFACE),
            ClassExistsTest(ADAPTEE_CLASS),
            ClassExistsTest(ADAPTER_CLASS),

            # 2. Relación: Adapter DEBE implementar el Target
            # (Verifica la relación de herencia/implementación)
            ClassInheritsTest(ADAPTER_CLASS, TARGET_INTERFACE),

            # 3. Relación: Adapter DEBE contener el Adaptee (Composición)
            FieldExistsTest(ADAPTER_CLASS, ADAPTER_FIELD), # Verifica que el campo exista
            # Verifica que el campo es del tipo Adaptee
            FieldTypeTest(
                class_name=ADAPTER_CLASS, 
                field_name=ADAPTER_FIELD, 
                expected_type=ADAPTEE_CLASS
            )
        ]
        # 4. Contratos de Interfaz
        # La interfaz Target debe declarar el método principal
        for target_method in TARGET_METHODS:
            self.suite.append(MethodExistsTest(class_name=TARGET_INTERFACE, method_name=target_method))
            # El adaptador debe implementar el método del Target (ya cubierto por ClassInheritsTest en algunos lenguajes)
            self.suite.append(MethodExistsTest(class_name=ADAPTER_CLASS, method_name=target_method))
            self.suite.append(InterfaceContractTest(TARGET_INTERFACE, target_method))

        # 5. Tests de Comportamiento (Integración)
        self.suite.append(UnitTestsPassTest())  # JUnit, Pytest, GTest deben pasar.
        
        # (Opcional) Test de Conformance para verificar la traducción/delegación
        # ConformanceTest("adapter_conformance.py.jinja", {...})
        
        return self.suite