import json
from typing import Dict, Any

from benchmark.reports import ReportFormatter


class HtmlFormatter(ReportFormatter):
    """Formatea la salida del informe como un fichero HTML."""

    def _get_styles(self) -> str:
        """Devuelve una cadena con CSS incrustado."""
        return """
        <style>
            body { font-family: -apple-system, BlinkMacSystemFont, "Segoe UI", Roboto, sans-serif;
                   line-height: 1.6; background-color: #f8f9fa; color: #212529; margin: 0; padding: 20px; }
            .container { max-width: 1000px; margin: 0 auto; background: #ffffff; 
                         border: 1px solid #dee2e6; border-radius: 8px; box-shadow: 0 4px 12px rgba(0,0,0,0.05); }
            header { background: #343a40; color: #ffffff; padding: 20px 30px; border-radius: 8px 8px 0 0; }
            h1 { margin: 0; }
            h2 { border-bottom: 2px solid #dee2e6; padding-bottom: 10px; margin-top: 30px; }
            .content { padding: 30px; }
            table { width: 100%; border-collapse: collapse; margin-top: 20px; }
            th, td { border: 1px solid #dee2e6; padding: 12px; text-align: left; }
            th { background-color: #f1f3f5; }
            .summary-table td { font-size: 1.1em; }
            .status-pass { color: #28a745; font-weight: bold; }
            .status-fail { color: #dc3545; font-weight: bold; }
            tr.fail-row { background-color: #fdf2f2; }
            pre { background: #e9ecef; padding: 10px; border-radius: 4px; 
                  white-space: pre-wrap; word-wrap: break-word; }
        </style>
        """

    def format(self, report_data: Dict[str, Any]) -> str:
        summary = report_data.get("summary", {})
        
        # --- Cabecera y Estilos ---
        html = f"<!DOCTYPE html>\n<html lang=\"es\">\n<head>\n"
        html += f"<meta charset=\"UTF-8\">\n<title>Informe: {report_data.get('project_name')}</title>\n"
        html += self._get_styles()
        html += "</head>\n<body>\n<div class=\"container\">\n"
        html += f"<header><h1>Informe de Benchmark</h1></header>\n"
        html += "<div class=\"content\">\n"
        html += f"<h2>Proyecto: {report_data.get('project_name')}</h2>\n"

        # --- Resumen ---
        status = '✅ ÉXITO' if summary.get('tests_failed', 1) == 0 else '❌ FALLO'
        html += "<h3>📊 Resumen</h3>\n<table class=\"summary-table\">\n"
        html += f"<tr><td>Resultado General</td><td class=\"{'status-pass' if status == '✅ ÉXITO' else 'status-fail'}\">{status}</td></tr>\n"
        html += f"<tr><td>Tasa de Éxito</td><td>{summary.get('success_rate', 0):.2f}%</td></tr>\n"
        html += f"<tr><td>Pruebas Pasadas</td><td>{summary.get('tests_passed', 0)} / {summary.get('total_tests', 0)}</td></tr>\n"
        html += "</table>\n"

        # --- Detalles de Pruebas ---
        html += "<h3>📋 Detalles de Pruebas</h3>\n<table>\n"
        html += "<tr><th>Prueba</th><th>Resultado</th><th>Mensaje</th><th>Detalles</th></tr>\n"
        
        for res in report_data.get("results", []):
            success = res["success"]
            status_class = "status-pass" if success else "status-fail"
            row_class = "" if success else "fail-row"
            status_icon = "✅" if success else "❌"
            
            # Formatear detalles para que se vean bien
            details_str = ""
            if res["details"]:
                # json.dumps asegura que el dict se imprima bonito
                details_str = json.dumps(res["details"], indent=2, ensure_ascii=False)
                details_str = f"<pre>{details_str}</pre>"

            html += f"<tr class=\"{row_class}\">\n"
            html += f"<td>{res['test_name']}</td>\n"
            html += f"<td class=\"{status_class}\">{status_icon} { 'ÉXITO' if success else 'FALLO' }</td>\n"
            html += f"<td>{res['message']}</td>\n"
            html += f"<td>{details_str}</td>\n"
            html += "</tr>\n"
        
        html += "</table>\n</div>\n</div>\n</body>\n</html>"
        return html