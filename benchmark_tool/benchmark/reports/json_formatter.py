import json
from typing import Dict, Any

from benchmark.reports import ReportFormatter


class JsonFormatter(ReportFormatter):
    """Format the report output as JSON."""
    
    def format(self, report_data: Dict[str, Any]) -> str:
        # The dictionary is already prepared, just dump it
        return json.dumps(report_data, indent=2)