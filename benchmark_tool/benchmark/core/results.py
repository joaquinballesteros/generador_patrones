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
        self.module_path: str = ""

    def __repr__(self) -> str:
        status = "✅ SUCCESS" if self.success else "❌ FAILURE"
        return f"[{status}] {self.test_name}: {self.message}"
    
    def to_dict(self) -> dict:
        """Returns a JSON-serializable version of the result."""
        return {
            "test_name": self.test_name,
            "success": self.success,
            "message": self.message,
            "details": self.details or {}
        }