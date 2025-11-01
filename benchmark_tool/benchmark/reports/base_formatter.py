from abc import ABC, abstractmethod
from typing import Dict, Any


class ReportFormatter(ABC):
    """Define the strategy interface to format a report data set."""

    @abstractmethod
    def format(self, report_data: Dict[str, Any]) -> str:
        """Given a report data dictionary, return a formatted string."""
        pass