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


# --- Helper 3: Calcular Complejidad (la versión Java) ---
def _get_java_method_complexity(method_node: javalang.tree.MethodDeclaration) -> int:
    """Calcula la Complejidad Ciclomática de un método Java."""
    complexity = 1 # Camino base
    
    # Nodos de decisión en Java
    decision_nodes = (
        javalang.tree.IfStatement,
        javalang.tree.ForStatement,
        javalang.tree.WhileStatement,
        javalang.tree.DoStatement,
        javalang.tree.SwitchStatementCase,
        javalang.tree.CatchClause,
        javalang.tree.TernaryExpression
    )
    
    # 'method_node' puede no tener cuerpo (ej. en una interfaz)
    if method_node.body is None:
        return 1
        
    # 'walk' itera por todos los nodos hijos
    for path, node in method_node.body.walk():
        if isinstance(node, decision_nodes):
            complexity += 1
            
        # '&&' y '||' también añaden complejidad
        if isinstance(node, javalang.tree.BinaryOperation) and node.operator in ('&&', '||'):
            complexity += 1
            
    return complexity


def _analyze_code_structure(project_path: Path, src_root: Path) -> dict[str, Any]:
    """
    Analiza todos los .java usando 'javalang' para extraer la 
    estructura (AST) y métricas.
    """
    print(f"Analizando estructura AST (Java) y Métricas de {project_path}...")
    
    class_info = {}
    total_loc = 0
    total_comment_lines = 0
    file_count = 0
    
    total_methods = 0
    total_complexity = 0
    total_interfaces = 0
    total_classes = 0

    # Buscamos en 'src/main/java', que es el estándar de Maven
    src_root = project_path / "src" / "main" / "java"
    if not src_root.exists():
        # Si no, buscamos en todo el proyecto
        src_root = project_path

    for java_file in src_root.rglob("*.java"):
        file_count += 1
        try:
            content = java_file.read_text(encoding="utf-8")
            
            # --- Métricas LOC (heurística simple) ---
            lines = content.splitlines()
            total_loc += len(lines)
            total_comment_lines += sum(1 for line in lines if line.strip().startswith('//'))
            # FIXME: Esto ignora comentarios /* ... */
            
            # --- Análisis AST ---
            tree = javalang.parse.parse(content)
            module_path = _java_file_to_package(src_root, java_file)

            for path, node in tree.filter(javalang.tree.TypeDeclaration):
                class_name = node.name
                
                if isinstance(node, javalang.tree.InterfaceDeclaration):
                    total_interfaces += 1
                    is_interface = True
                else:
                    total_classes += 1
                    is_interface = False
                
                # 1. Herencia y Tipos
                bases = []
                if node.extends:
                    bases.append(node.extends.name)
                if node.implements:
                    bases.extend([imp.name for imp in node.implements])
                
                # 2. Métodos y Complejidad
                class_methods = {}
                for method in node.methods:
                    total_methods += 1
                    method_name = method.name
                    args = [p.name for p in method.parameters]
                    complexity = _get_java_method_complexity(method)
                    total_complexity += complexity
                    
                    class_methods[method_name] = {
                        "args": args,
                        "complexity": complexity
                    }

                # 3. Atributos (Campos)
                attributes = {}
                for field in node.fields:
                    field_type = field.type.name if field.type else None
                    for declarator in field.declarators:
                        attributes[declarator.name] = {
                            "annotated_type": field_type,
                            "inferred_type": None # Java es estático, el tipo anotado es el tipo.
                        }

                class_info[class_name] = {
                    "bases": bases,
                    "attributes": attributes,
                    "methods": class_methods,
                    "module_path": module_path,
                    "is_interface_heuristic": is_interface
                }

        except Exception as e:
            print(f"Advertencia: No se pudo parsear {java_file}. {e}")
    
    # --- Agregación final de Métricas ---
    avg_complexity = (total_complexity / total_methods) if total_methods > 0 else 0
    avg_methods_per_class = (total_methods / total_classes) if total_classes > 0 else 0
    
    return {
        "class_info": class_info,
        "metrics": {
            "file_count": file_count,
            "total_loc": total_loc,
            "comment_loc": total_comment_lines,
            "code_loc": total_loc - total_comment_lines,
            "total_classes": total_classes + total_interfaces,
            "interface_count": total_interfaces,
            "concrete_class_count": total_classes,
            "total_methods": total_methods,
            "total_complexity": total_complexity,
            "average_complexity": avg_complexity,
            "average_methods_per_class": avg_methods_per_class
        }
    }