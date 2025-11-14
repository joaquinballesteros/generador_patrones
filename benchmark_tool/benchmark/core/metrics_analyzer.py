import subprocess
import sys
import xml.etree.ElementTree as ET
from pathlib import Path
from typing import Dict, Any, List


def analyze_metrics_with_lizard(project_path: Path, languages: List[str]) -> Dict[str, Any]:
    """
    Ejecuta Lizard en un proyecto y parsea el resultado XML
    para devolver el diccionario de métricas estándar.
    
    Esta versión es robusta y puede parsear tanto el formato
    '<summary>' como el formato '<cppncss>' (el que has mostrado).
    """
    
    # Inicializa el diccionario de métricas
    metrics = {
        "file_count": 0,
        "total_loc": 0,
        "comment_loc": 0,
        "code_loc": 0,
        "total_classes": 0,
        "interface_count": 0,
        "concrete_class_count": 0,
        "total_methods": 0,
        "total_complexity": 0,
        "average_complexity": 0.0,
    }

    try:
        # 1. Construir el comando
        lang_args = [f"-l{lang}" for lang in languages]
        # Usamos --xml, que es el comando estándar
        cmd = ["lizard"] + lang_args + ["--xml", str(project_path)]
                
        # 2. Ejecutar Lizard
        result = subprocess.run(cmd, capture_output=True, text=True, check=True, timeout=120)
        
        # 3. Parsear el XML
        root = ET.fromstring(result.stdout)

        # --- Intento 1: Parsear el formato <summary> (estándar) ---
        summary = root.find(".//summary")
        if summary is not None:
            nloc = float(summary.find("nloc").text)
            fun_count = float(summary.find("fun_count").text)
            total_cc = float(summary.find("cyclomatic_complexity").text) # Total CC
            
            metrics["file_count"] = int(summary.find("file_count").text)
            metrics["total_loc"] = nloc
            metrics["code_loc"] = nloc
            metrics["total_methods"] = fun_count
            metrics["total_complexity"] = total_cc
            if fun_count > 0:
                metrics["average_complexity"] = total_cc / fun_count
            return metrics

        # --- Intento 2: Parsear el formato <cppncss> (el que has mostrado) ---
        file_measure = root.find(".//measure[@type='File']")
        if file_measure is not None:
            nloc_node = file_measure.find("sum[@label='NCSS']")
            fun_count_node = file_measure.find("sum[@label='Functions']")
            ccn_node = file_measure.find("sum[@label='CCN']")
            
            # Contar el número de ficheros listados
            file_items = file_measure.findall("item")
            
            # Encontrar el *último* nodo de 'average CCN'
            avg_ccn_nodes = file_measure.findall("average[@label='CCN']")
            
            if nloc_node is not None and fun_count_node is not None and ccn_node is not None and avg_ccn_nodes:
                nloc = float(nloc_node.get("value"))
                fun_count = float(fun_count_node.get("value"))
                total_cc = float(ccn_node.get("value"))
                avg_cc = float(avg_ccn_nodes[-1].get("value")) # Coge el último
                
                metrics["file_count"] = len(file_items)
                metrics["total_loc"] = nloc
                metrics["code_loc"] = nloc
                metrics["total_methods"] = fun_count
                metrics["total_complexity"] = total_cc
                metrics["average_complexity"] = avg_cc
                return metrics

        # Si ninguno de los dos parsers funcionó
        print("Error: No se pudo encontrar <summary> o <measure type='File'> en la salida XML de Lizard.")
        return metrics

    except FileNotFoundError as e:
        print("Error: Lizard no está instalado o no se encuentra en el PATH.", file=sys.stderr)
        raise e
    except subprocess.CalledProcessError as e:
        print(f"Error al ejecutar Lizard. ¿Ruta del proyecto correcta? {e.stderr}", file=sys.stderr)
        print(f"STDOUT: {e.stdout}") # Imprime la salida aunque falle
        raise e
    except Exception as e:
        print(f"Error parseando la salida de Lizard: {e}", file=sys.stderr)
        raise e