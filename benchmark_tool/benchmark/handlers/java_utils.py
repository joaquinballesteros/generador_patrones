import os
import sys
from pathlib import Path
from typing import Any

import javalang


# --- Helper 1: Encontrar el ejecutable de Maven ---
def _find_maven_executable(project_path: Path) -> str:
    """
    Busca el Maven Wrapper (mvnw) para consistencia.
    Si no existe, usa el 'mvn' del sistema.
    """
    mvnw_cmd = "mvnw.cmd" if sys.platform == "win32" else "mvnw"
    if (project_path / mvnw_cmd).exists():
        # Ejecutar el wrapper local
        return str(project_path / mvnw_cmd)
    
    # Usar el mvn del sistema
    return "mvn"

# --- Helper 2: Convertir ruta de fichero a paquete Java ---
def _java_file_to_package(project_root: Path, file_path: Path) -> str:
    """
    Convierte '.../src/main/java/com/mypackage/MyClass.java'
    en 'com.mypackage.MyClass'.
    """
    try:
        # Encuentra el directorio 'java'
        src_main_java = next(p for p in file_path.parents if p.name == "java")
        relative_path = file_path.relative_to(src_main_java)
    except StopIteration:
        # Si no está en 'src/main/java', usa una heurística
        relative_path = file_path.relative_to(project_root)

    # Quita .java y reemplaza / por .
    return str(relative_path.with_suffix("")).replace(os.path.sep, '.')


def _get_java_method_complexity(method_node: javalang.tree.MethodDeclaration) -> int:
    """Calcula la Complejidad Ciclomática de un método Java."""
    complexity = 1 # Camino base
    
    if method_node.body is None:
        return 1
        
    decision_nodes_filter = (
        javalang.tree.IfStatement,
        javalang.tree.ForStatement,
        javalang.tree.WhileStatement,
        javalang.tree.DoStatement,
        javalang.tree.SwitchStatementCase,
        javalang.tree.CatchClause,
        javalang.tree.TernaryExpression
    )
    
    # Esta línea es correcta: solo contamos cuántos nodos hay.
    complexity += len(list(method_node.filter(decision_nodes_filter)))
    
    # --- ¡AQUÍ ESTÁ LA CORRECCIÓN! ---
    # Debemos desempaquetar la tupla (path, node) que devuelve .filter()
    
    for path, op_node in method_node.filter(javalang.tree.BinaryOperation):
        # Ahora 'op_node' es el nodo real (no la tupla)
        if op_node.operator in ('&&', '||'):
            complexity += 1
            
    return complexity


def _analyze_code_structure(project_path: Path, 
                              src_root: Path, 
                              metrics_base: dict[str, Any]) -> dict[str, Any]:
    """
    Analiza todos los .java usando 'javalang' (para AST) y
    combina los resultados con las métricas de Lizard.
    """
    print(f"Analizando estructura AST (Java) de {project_path}...")
    
    class_info = {}
    
    # --- Contadores de AST (que Lizard no puede hacer) ---
    total_interfaces = 0
    total_classes = 0 # Clases concretas

    # --- Contadores de Líneas (para la fórmula) ---
    total_lines_manual = 0
    total_blank_lines_manual = 0

    for java_file in src_root.rglob("*.java"):
        try:
            content = java_file.read_text(encoding="utf-8")
            
            # --- Lógica de conteo de líneas (para tu fórmula) ---
            lines = content.splitlines()
            total_lines_manual += len(lines)
            for line in lines:
                if not line.strip(): # Línea vacía
                    total_blank_lines_manual += 1
            
            # --- Análisis AST (Tu lógica, ¡casi intacta!) ---
            tree = javalang.parse.parse(content)
            module_path = _java_file_to_package(src_root, java_file)
            package_name = _get_java_package_name(src_root, java_file)

            for path, node in tree.filter(javalang.tree.TypeDeclaration):
                class_name_short = node.name
                fqcn = f"{package_name}.{class_name_short}" if package_name else class_name_short

                if isinstance(node, javalang.tree.InterfaceDeclaration):
                    total_interfaces += 1
                    is_interface = True
                else:
                    total_classes += 1
                    is_interface = False
                
                bases = []
                if isinstance(node, javalang.tree.ClassDeclaration) and node.extends:
                    bases.append(node.extends.name)
                elif isinstance(node, javalang.tree.InterfaceDeclaration) and node.extends:
                    bases.extend([ext.name for ext in node.extends])
                if isinstance(node, javalang.tree.ClassDeclaration) and node.implements:
                    bases.extend([imp.name for imp in node.implements])

                # 2. Métodos (sin complejidad)
                class_methods = {}
                for method in node.methods:
                    method_name = method.name
                    args = [p.name for p in method.parameters]
                    # ¡Ya no calculamos la complejidad aquí!
                    class_methods[method_name] = {
                        "args": args,
                        "complexity": 0 # Lizard calcula el total
                    }

                # 3. Atributos (Tu lógica, intacta)
                attributes = {}
                for field in node.fields:
                    field_type = field.type.name if field.type else None
                    for declarator in field.declarators:
                        attributes[declarator.name] = {
                            "annotated_type": field_type,
                            "inferred_type": None
                        }

                class_info[fqcn] = {
                    "bases": bases,
                    "attributes": attributes,
                    "methods": class_methods,
                    "module_path": module_path,
                    "is_interface_heuristic": is_interface
                }

        except Exception as e:
            # (El helper de debug "ruidoso")
            print(f"\n--- ¡ERROR DE PARSEO DETALLADO! ---")
            print(f"Advertencia: No se pudo parsear {java_file}.")
            print(f"Error: {e}")
            print(f"-----------------------------------\n")

    
    # --- Agregación final de Métricas ---
    
    # 1. Empezar con el diccionario de Lizard
    metrics = metrics_base
    
    # 2. Añadir los conteos del AST
    metrics["total_classes"] = total_classes + total_interfaces
    metrics["interface_count"] = total_interfaces
    metrics["concrete_class_count"] = total_classes
    
    # 3. Aplicar tu fórmula de líneas
    lizard_nloc = metrics["code_loc"] # nloc de Lizard
    comment_lines = total_lines_manual - total_blank_lines_manual - lizard_nloc
    
    metrics["comment_loc"] = max(0, int(comment_lines))
    metrics["total_loc"] = total_lines_manual # Líneas físicas totales
    
    # (Lizard ya nos dio file_count, total_methods, total_complexity, y average_complexity)
    
    return {
        "class_info": class_info,
        "metrics": metrics
    }


def _get_java_package_name(src_root: Path, file_path: Path) -> str:
    """
    Calcula el nombre del paquete desde la ruta del fichero.
    src_root: .../src/main/java
    file_path: .../src/main/java/com/mypackage/MyClass.java
    Devuelve: "com.mypackage"
    """
    try:
        # Obtenemos la ruta relativa al directorio 'java'
        relative_path = file_path.relative_to(src_root)
        
        # Quitamos el nombre del fichero (MyClass.java)
        package_path = relative_path.parent
        
        # Reemplazamos separadores (/) por puntos (.)
        return str(package_path).replace(os.path.sep, '.')
    except Exception:
        return "" # Paquete por defecto (default package)