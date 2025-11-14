import subprocess
import csv # ¡Sigue siendo necesario!
import io # ¡Sigue siendo necesario!
from pathlib import Path
import sys
from typing import Dict, Any, List

def analyze_metrics_with_lizard(project_path: Path, languages: List[str]) -> Dict[str, Any]:
    """
    Ejecuta Lizard en un proyecto y parsea el resultado CSV
    (sin cabeceras) para devolver un diccionario de métricas completo.
    """
    
    # Prepara el diccionario de métricas
    metrics = {
        "file_count": 0,
        "total_loc": 0,       # (Suma de 'length' de funciones)
        "comment_loc": 0,     # (El AST debe rellenar esto)
        "code_loc": 0,        # (Suma de 'nloc' de funciones)
        "total_classes": 0,   # (El AST debe rellenar esto)
        "interface_count": 0, # (El AST debe rellenar esto)
        "concrete_class_count": 0, # (El AST debe rellenar esto)
        "total_methods": 0,   
        "total_complexity": 0, # (Suma de 'ccn')
        "average_complexity": 0.0,
        "total_tokens": 0,
        "total_parameters": 0,
        "max_complexity": 0,
        "max_parameters": 0,
        "complex_methods_count": 0
    }
    
    COMPLEXITY_THRESHOLD = 10
    file_set = set() # Para contar ficheros únicos

    try:
        # 1. Construir el comando
        lang_args = [f"-l{lang}" for lang in languages]
        # --csv sigue siendo correcto
        cmd = ["lizard"] + lang_args + ["--csv", str(project_path)]
        
        print(f"\n[DEBUG] Ejecutando comando Lizard: {' '.join(cmd)}\n")
        
        # 2. Ejecutar Lizard
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=120)
        
        # 3. Parsear el CSV (¡AQUÍ ESTÁ EL CAMBIO!)
        csv_data = io.StringIO(result.stdout)
        
        # ¡CAMBIO! Usamos csv.reader, NO DictReader
        reader = csv.reader(csv_data)
        
        for row in reader:
            # 'row' es ahora una lista de strings. Ej:
            # ['13', '9', '96', '1', '19', '...', '.../file.py', ...]
            
            if not row: # Saltar líneas vacías
                continue
                
            try:
                # --- ¡CAMBIO! Accedemos por índice ---
                # (Basado en el formato estándar de Lizard)
                nloc = int(row[0])
                ccn = int(row[1])
                tokens = int(row[2])
                params = int(row[3])
                length = int(row[4])
                file_path = row[6] # El índice 6 es la ruta del fichero
                
                # --- El resto de la lógica de suma es idéntica ---
                metrics["total_loc"] += length
                metrics["code_loc"] += nloc
                metrics["total_methods"] += 1
                metrics["total_complexity"] += ccn
                metrics["total_tokens"] += tokens
                metrics["total_parameters"] += params
                
                # Calcular máximos y umbrales
                if ccn > metrics["max_complexity"]:
                    metrics["max_complexity"] = ccn
                if params > metrics["max_parameters"]:
                    metrics["max_parameters"] = params
                if ccn > COMPLEXITY_THRESHOLD:
                    metrics["complex_methods_count"] += 1
                
                # Añadir el fichero al set
                file_set.add(file_path)
                
            except (ValueError, TypeError, IndexError):
                # Si una fila está corrupta o no es un número, la saltamos
                continue 

        # 4. Calcular los promedios finales
        metrics["file_count"] = len(file_set)
        if metrics["total_methods"] > 0:
            metrics["average_complexity"] = metrics["total_complexity"] / metrics["total_methods"]
            
        return metrics

    except FileNotFoundError as e:
        print("Error: Lizard no está instalado...", file=sys.stderr)
        raise e
    except subprocess.CalledProcessError as e:
        print(f"Error al ejecutar Lizard: {e.stderr}", file=sys.stderr)
        raise e
    except Exception as e:
        print(f"Error parseando la salida CSV de Lizard: {e}", file=sys.stderr)
        raise e
    

def generate_lizard_html_report(project_path: Path, 
                                project_zip_stem: str, 
                                reports_dir_name: str = "reports"):
    """
    Genera un informe HTML interactivo usando 'lizard -H' y lo guarda
    en el directorio de informes especificado.

    Falla silenciosamente si Lizard no está instalado o falla.

    :param project_path: La ruta al directorio del proyecto descomprimido a analizar.
    :param project_zip_stem: El nombre base (sin .zip) del fichero zip original.
    :param reports_dir_name: El nombre del directorio donde se guardarán los informes.
    """
    print("Generando reporte HTML interactivo de Lizard...")
    try:
        # 1. Crear el directorio de informes
        reports_dir = Path(reports_dir_name)
        reports_dir.mkdir(exist_ok=True)
        
        # 2. Definir el nombre del fichero de salida
        report_name = f"{project_zip_stem}_lizard_report.html"
        report_path = reports_dir / report_name

        # 3. Definir el comando
        cmd = [
            "lizard",
            "-H",  # Generar HTML interactivo
            str(project_path) # Analizar el directorio descomprimido
        ]

        # 4. Ejecutar el comando y guardar la salida en el fichero
        with open(report_path, 'w', encoding='utf-8') as f_out:
            subprocess.run(
                cmd, 
                stdout=f_out, # Redirigir la salida HTML al fichero
                stderr=subprocess.PIPE, # Capturar errores
                text=True,
                check=True
            )
        print(f"Reporte HTML de Lizard guardado en: {report_path}")

    except Exception as e:
        # Falla silenciosamente para no detener el benchmark
        print(f"ADVERTENCIA: No se pudo generar el reporte HTML de Lizard: {e}")