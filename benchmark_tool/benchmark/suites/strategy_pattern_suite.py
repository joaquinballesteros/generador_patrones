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


class StrategySuiteBuilder(BaseSuiteBuilder):
    """Create the full set of tests to validate the Strategy Pattern."""
    
    def build_suite(self) -> list[BenchmarkTest]:
        """Build the benchmark test suite dynamically."""
        try:
            # Extract Roles from mapping data
            classes = self.mapping_data["classes"]
            methods = self.mapping_data["methods"]
            fields = self.mapping_data["fields"]
            
            CONTEXT_CLASS = classes["context"]
            INTERFACE_CLASS = classes["interface"]
            CONCRETE_STRATEGIES = classes["concrete_strategies"]
            INTERFACE_METHOD = methods["interface_exec"]
            
        except KeyError as e:
            raise KeyError(f"The mapping file is missing a required key: {e}")

        # Build the Test List
        self.suite = [
            CompilationTest(),
            CodeMetricsTest(),
            AverageComplexityTest(max_threshold=10),
            AverageFunctionLengthTest(threshold=20),
            AverageMethodsPerClassTest(max_threshold=10), # Comúnmente < 10
            ComplexMethodsCountTest(max_allowed_count=0), # Clean Code recomienda 0
            MaxComplexityTest(threshold=10), # Un poco más permisivo
            MaxParametersTest(threshold=3), # Métodos con más de 3 parámetros son sospechosos
            CommentRatioTest(min_ratio_percent=5), # Al menos un 5%
            ClassExistsTest(CONTEXT_CLASS),  # The context
            ClassExistsTest(INTERFACE_CLASS),  # The interface/strategy base
            FieldExistsTest(CONTEXT_CLASS, fields["context_field"]),
            FieldTypeTest(class_name=CONTEXT_CLASS, field_name=fields["context_field"], expected_type=INTERFACE_CLASS),
            MethodExistsTest(class_name=CONTEXT_CLASS, method_name=methods['context_setter']),
            MethodExistsTest(class_name=CONTEXT_CLASS, method_name=methods['context_exec']),
            MethodExistsTest(class_name=INTERFACE_CLASS, method_name=methods['interface_exec']),
            InterfaceContractTest(INTERFACE_CLASS, INTERFACE_METHOD),
        ]

        # Dynamic generation
        for concrete_class in CONCRETE_STRATEGIES:
            self.suite.append(ClassExistsTest(concrete_class))
            self.suite.append(ClassInheritsTest(concrete_class, INTERFACE_CLASS))

        # Anti-pattern: Should not exist a class "Strategy"
        if INTERFACE_CLASS != "Strategy":
            self.suite.append(ClassExistsTest("Strategy", required=False))  

        # Configure conformance tests
        # if len(CONCRETE_STRATEGIES) >= 2:
        #     class_roles = {
        #         "context": CONTEXT_CLASS,
        #         "interface": INTERFACE_CLASS,
        #         "concrete_1": CONCRETE_STRATEGIES[0],
        #         "concrete_2": CONCRETE_STRATEGIES[1],
        #     }
        #     self.suite.append(
        #         ConformanceTest("strategy_conformance.py.jinja", class_roles, methods)
        #     )
        # else:
        #     print("Warning: ConformanceTest was omitted. At least 2 concrete strategies are required.")

        # # Add unit tests
        # self.suite.append(UnitTestsPassTest())
        
        return self.suite