from benchmark.tests import BenchmarkTest

from .base_suite_builder import BaseSuiteBuilder
from .strategy_pattern_suite import StrategySuiteBuilder
from .singleton_pattern_suite import SingletonSuiteBuilder


__all__ = ['BaseSuiteBuilder']


# Registry Pattern to create the registry: a simple dictionary that maps
_SUITE_REGISTRY = {
    "strategy": StrategySuiteBuilder,
    "singleton": SingletonSuiteBuilder,
}


def get_suite_by_name(pattern_name: str, mapping_data: dict[str, str]) -> list[BenchmarkTest]:
    """Checks the suite registry and returns the test suite for the requested pattern."""

    BuilderClass = _SUITE_REGISTRY.get(pattern_name.lower())
    
    if BuilderClass is None:
        raise ValueError(
            f"Unknown pattern: '{pattern_name}'. "
            f"Supported patterns: {list(_SUITE_REGISTRY.keys())}"
        )
    builder = BuilderClass(mapping_data)
    return builder.build_suite()