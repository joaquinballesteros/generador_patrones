import io
import csv
import json
from typing import Dict, Any

from benchmark.reports import ReportFormatter


class CsvFormatter(ReportFormatter):
    """Formatea la salida del informe como un fichero CSV."""
    
    def format(self, report_data: Dict[str, Any]) -> str:
        """
        Genera un CSV con una fila por cada resultado de prueba.
        El resumen se omite, ya que el CSV es para análisis de datos.
        """
        
        # Usamos io.StringIO para escribir en un "fichero en memoria"
        output = io.StringIO()
        
        # El CSV necesita un "escritor"
        writer = csv.writer(output, quoting=csv.QUOTE_MINIMAL)
        
        # 1. Escribir la cabecera (Header)
        writer.writerow([
            "project_name", 
            "test_name", 
            "success", 
            "message", 
            "details"
        ])
        
        project_name = report_data.get('project_name', 'unknown_project')
        
        # 2. Escribir una fila por cada prueba
        for res in report_data.get("results", []):
            
            # Convertimos el dict de 'details' en un string JSON
            # para que quepa en una sola celda de CSV.
            details_str = json.dumps(res.get("details", {}))
            
            writer.writerow([
                project_name,
                res.get("test_name"),
                res.get("success"),
                res.get("message"),
                details_str
            ])
            
        # 3. Devolver el contenido del "fichero en memoria"
        return output.getvalue()