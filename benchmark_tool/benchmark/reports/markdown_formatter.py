
from typing import Dict, Any

from benchmark.reports import ReportFormatter


class MarkdownFormatter(ReportFormatter):
    """Formatea la salida del informe como Markdown."""
    
    def format(self, report_data: Dict[str, Any]) -> str:
        lines = []
        summary = report_data.get("summary", {})
        
        # 1. Cabecera y Resumen
        lines.append(f"# Informe para: {report_data.get('project_name')}")
        lines.append("---")
        lines.append("## 📊 Resumen")
        
        status = '✅ ÉXITO' if summary.get('tests_failed', 1) == 0 else '❌ FALLO'
        lines.append(f"* **Resultado General:** {status}")
        lines.append(f"* **Tasa de Éxito:** {summary.get('success_rate', 0):.2f}%")
        lines.append(f"* **Pruebas Pasadas:** {summary.get('tests_passed', 0)} / {summary.get('total_tests', 0)}")
        
        # 2. Detalles de Pruebas
        lines.append("\n## 📋 Detalles de Pruebas")
        for res in report_data.get("results", []):
            icon = "✅" if res["success"] else "❌"
            lines.append(f"### {icon} {res['test_name']}")
            lines.append(f"* **Mensaje:** {res['message']}")
            if not res["success"] and res["details"]:
                lines.append(f"* **Detalles:** `{res['details']}`")

        return "\n".join(lines)