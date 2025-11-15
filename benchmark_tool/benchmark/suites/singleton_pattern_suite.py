from benchmark.tests.infrastructure_tests import CompilationTest
from benchmark.tests.structural_tests import (
    ClassExistsTest, 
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


class SingletonSuiteBuilder(BaseSuiteBuilder):
    """Create the full set of tests to validate the Singleton Pattern."""
    
    def build_suite(self) -> list[BenchmarkTest]:
        """Build the benchmark test suite dynamically."""
        try:
            # Extract Roles from mapping data
            classes = self.mapping_data["classes"]
            methods = self.mapping_data["methods"]
            fields = self.mapping_data["fields"]
            
            SINGLETON_CLASS = classes["singleton"]
            STATIC_METHOD = methods["static_method"]
            INSTANCE_FIELD = fields["instance_field"]
            
        except KeyError as e:
            raise KeyError(f"The mapping file is missing a required key: {e}")

        # Build the Test List
        self.suite = [
            CodeMetricsTest(),
            CompilationTest(),
            ClassExistsTest(SINGLETON_CLASS),  # Exist the singleton class?
            FieldExistsTest(SINGLETON_CLASS, INSTANCE_FIELD),  # Exist the static instance field?
            MethodExistsTest(SINGLETON_CLASS, STATIC_METHOD),  # Exist the static access method?
            FieldTypeTest(class_name=SINGLETON_CLASS, field_name=INSTANCE_FIELD, expected_type=SINGLETON_CLASS),  # Instance field type?
        ]

        # Configure conformance tests
        class_roles = {
            "singleton": SINGLETON_CLASS
        }
        method_roles = {
            "static_method": STATIC_METHOD
        }
        self.suite.append(
            ConformanceTest(
                template_name="singleton_conformance.py.jinja",
                class_roles=class_roles,
                method_roles=method_roles
            )
        )

        # Add unit tests
        self.suite.append(UnitTestsPassTest())

        return self.suite