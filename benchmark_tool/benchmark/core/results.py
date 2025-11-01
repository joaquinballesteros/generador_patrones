from typing import Any


class TestResult:
    """A simple Data Transfer Object (DTO) for passing results."""

    def __init__(self, 
                 test_name: str, 
                 success: bool, 
                 message: str, 
                 details: dict[Any, Any] = None) -> None:
        self.test_name = test_name
        self.success = success
        self.message = message
        self.details = details or {}

    def __repr__(self) -> str:
        status = "✅ SUCCESS" if self.success else "❌ FAILURE"
        return f"[{status}] {self.test_name}: {self.message}"