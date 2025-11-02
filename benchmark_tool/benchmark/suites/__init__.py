from benchmark.tests import BenchmarkTest
from .strategy_pattern_suite import get_suite as strategy_suite
from .singleton_pattern_suite import get_suite as singleton_suite


# Registry Pattern to create the registry: a simple dictionary that maps
_SUITE_REGISTRY = {
    "strategy": strategy_suite,
    "singleton": singleton_suite,
}


def get_suite_by_name(pattern_name: str) -> list[BenchmarkTest]:
    """Checks the suite registry and returns the test suite for the requested pattern."""
    suite_func = _SUITE_REGISTRY.get(pattern_name.lower())
    
    if suite_func is None:
        raise ValueError(
            f"Unknown pattern: '{pattern_name}'. "
            f"Supported patterns: {list(_SUITE_REGISTRY.keys())}"
        )

    # Call the function (e.g., strategy_suite()) and return the list
    return suite_func()