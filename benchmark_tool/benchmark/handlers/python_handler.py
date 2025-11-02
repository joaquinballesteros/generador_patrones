import subprocess
import sys
import ast
import os
from pathlib import Path
from typing import Any, Optional

import jinja2

from benchmark.core import TestResult
from benchmark.handlers import LanguageHandler


class CyclomaticComplexityVisitor(ast.NodeVisitor):
    """
    Cuenta SÓLO los puntos de decisión (ramas).
    La lógica principal sumará 1 (el camino base) por cada método.
    """
    def __init__(self):
        self.complexity_points = 0 # Empezamos en 0

    def visit_If(self, node):
        self.complexity_points += 1
        self.generic_visit(node)

    def visit_For(self, node):
        self.complexity_points += 1
        self.generic_visit(node)
    
    def visit_While(self, node):
        self.complexity_points += 1
        self.generic_visit(node)
    
    def visit_ExceptHandler(self, node):
        self.complexity_points += 1
        self.generic_visit(node)

    def visit_And(self, node):
        self.complexity_points += 1
        self.generic_visit(node)

    def visit_Or(self, node):
        self.complexity_points += 1
        self.generic_visit(node)
    
    def visit_comprehension(self, node):
        self.complexity_points += 1
        self.generic_visit(node)
    
    # Python 3.8+
    def visit_NamedExpr(self, node): # 'if a := b:'
        self.complexity_points += 1
        self.generic_visit(node)

    # Versiones Async
    def visit_AsyncFor(self, node):
        self.complexity_points += 1
        self.generic_visit(node)
    
    def visit_AsyncWith(self, node):
        self.complexity_points += 1
        self.generic_visit(node)


class ClassFinder(ast.NodeVisitor):
    """
    Visitante de AST que recopila info de clases:
    - Clases base
    - Métodos
    - Atributos (con tipo anotado e inferido)
    """
    def __init__(self):
        # La estructura de class_info ahora es más rica
        self.class_info = {} # { "ClassName": {"bases": [], "attributes": {}, "methods": []} }
        self.current_module: str | None = None

    def set_current_module(self, module_path: str) -> None:
        """Establece el módulo que se está parseando AHORA."""
        self.current_module = module_path

    def _get_node_name(self, node) -> str | None:
        """
        Helper para extraer un nombre de un nodo AST, 
        desempaquetando Optional[T], Union[T, None] y T | None.
        """
        
        # Caso Base 1: Nombre simple
        if isinstance(node, ast.Name):
            return node.id  # Ej: IPaymentStrategy

        # Caso Base 2: Atributo
        if isinstance(node, ast.Attribute):
            return node.attr # Ej: typing.List -> List

        # Caso Base 3: Llamada a constructor
        if isinstance(node, ast.Call):
            # Ej: CreditCardPayment() -> "CreditCardPayment"
            return self._get_node_name(node.func)

        # Caso Base 4: El tipo 'None'
        if isinstance(node, ast.Constant) and node.value is None:
            return "None"

        # --- NUEVA LÓGICA ---

        # Caso 1: Optional[Type] o Union[Type, None] (Python < 3.10)
        if isinstance(node, ast.Subscript):
            value_name = self._get_node_name(node.value)
            
            # Si es Optional[X] o Union[X, Y, ...]
            if value_name in ('Optional', 'Union'):
                # 'node.slice' puede ser un solo nodo (Optional) o una Tupla (Union)
                if isinstance(node.slice, ast.Tuple): # Union[X, Y, ...]
                    # Buscamos el primer tipo que NO sea None
                    for el in node.slice.elts:
                        type_name = self._get_node_name(el)
                        if type_name != "None":
                            return type_name # Devolvemos el primer tipo no-None
                else: 
                    # Es Optional[X], el slice es solo X
                    return self._get_node_name(node.slice) 

        # Caso 2: Type | None (Python 3.10+)
        if isinstance(node, ast.BinOp) and isinstance(node.op, ast.BitOr):
            left_type = self._get_node_name(node.left)
            right_type = self._get_node_name(node.right)
            
            # Devuelve el que no sea 'None'
            if left_type != "None":
                return left_type
            if right_type != "None":
                return right_type
        
        # --- FIN NUEVA LÓGICA ---
        
        return None # No pudimos inferir un nombre simple

    def visit_ClassDef(self, node: ast.ClassDef):
        class_name = node.name
        base_names = [self._get_node_name(b) for b in node.bases if self._get_node_name(b)]
        
        is_interface = "ABC" in base_names # or class_name.startswith("I")

        class_data = {
            "bases": base_names,
            "attributes": {}, # <-- Ahora es un dict
            "methods": {},
            "module_path": self.current_module,
            "is_interface_heuristic": is_interface
        }
        self.class_info[class_name] = class_data

        for item in node.body:
            attr_name = None
            attr_data = {"annotated_type": None, "inferred_type": None}

            if isinstance(item, ast.FunctionDef):
                method_name = item.name
                # Extraemos todos los args posicionales que NO sean 'self'
                arg_names = [
                    arg.arg for arg in item.args.args 
                    if arg.arg != 'self'
                ]

                cc_visitor = CyclomaticComplexityVisitor()
                cc_visitor.visit(item) # Visita el nodo del MÉTODO
                # La complejidad es 1 (el camino base) + los puntos de decisión
                complexity = 1 + cc_visitor.complexity_points

                # Guardamos los metadatos del método
                class_data["methods"][method_name] = {"args": arg_names,
                                                      "complexity": complexity}
                if item.name == "__init__":
                    # Analiza 'self.x' DENTRO de __init__
                    self._find_init_attributes(item, class_data["attributes"])
            
            # Atributo de clase con type hint: 'name: str' o 'name: str = "val"'
            elif isinstance(item, ast.AnnAssign):
                if isinstance(item.target, ast.Name):
                    attr_name = item.target.id
                    attr_data["annotated_type"] = self._get_node_name(item.annotation)
                    if item.value: # Si tiene un valor asignado (name: str = "val")
                        attr_data["inferred_type"] = self._get_node_name(item.value)
                    
            # Atributo de clase simple: 'name = "value"'
            elif isinstance(item, ast.Assign):
                if len(item.targets) == 1 and isinstance(item.targets[0], ast.Name):
                    attr_name = item.targets[0].id
                    attr_data["inferred_type"] = self._get_node_name(item.value)
            
            if attr_name:
                self.class_info[class_name]["attributes"][attr_name] = attr_data

    def _find_init_attributes(self, 
                              init_node: ast.FunctionDef, 
                              attributes_dict: dict):
        """
        Helper para buscar 'self.x' en __init__, AHORA consciente
        de los type hints de los parámetros de __init__.
        """
        
        # 1. Creamos un mapa de los type hints de los parámetros
        param_type_hints = {}
        for arg in init_node.args.args:
            if arg.arg == 'self':
                continue
            if arg.annotation:
                param_type_hints[arg.arg] = self._get_node_name(arg.annotation)
            else:
                param_type_hints[arg.arg] = None # No hint

        # 2. Iteramos el cuerpo de __init__ (como antes)
        for stmt in init_node.body:
            attr_name = None
            attr_data = {"annotated_type": None, "inferred_type": None}
            assigned_value_name = None # El nombre de lo que se asigna

            # Case 1: self.x: Type = ... (AnnAssign)
            if (isinstance(stmt, ast.AnnAssign) and
                isinstance(stmt.target, ast.Attribute) and
                isinstance(stmt.target.value, ast.Name) and
                stmt.target.value.id == "self"):
                
                attr_name = stmt.target.attr
                attr_data["annotated_type"] = self._get_node_name(stmt.annotation)
                if stmt.value:
                    assigned_value_name = self._get_node_name(stmt.value)
            
            # Case 2: self.x = ... (Assign)
            elif (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and
                isinstance(stmt.targets[0], ast.Attribute) and
                isinstance(stmt.targets[0].value, ast.Name) and
                stmt.targets[0].value.id == "self"):
                
                attr_name = stmt.targets[0].attr
                assigned_value_name = self._get_node_name(stmt.value)

            # 3. Lógica de Inferencia (¡Aquí está la magia!)
            if assigned_value_name:
                # Si el valor asignado (ej: 'initial_strategy')
                # estaba en los parámetros de __init__...
                if assigned_value_name in param_type_hints:
                    # ... usamos el type hint de ESE parámetro.
                    attr_data["inferred_type"] = param_type_hints[assigned_value_name]
                else:
                    # ... si no, es una asignación normal (ej: CreditCardPayment())
                    attr_data["inferred_type"] = assigned_value_name

            if attr_name and attr_name not in attributes_dict:
                attributes_dict[attr_name] = attr_data


class PythonHandler(LanguageHandler):
    """Concrete strategy for handling Python projects."""
    
    def setup_environment(self, project_path: Path) -> TestResult:
        # Logic to create a virtual environment and run 'pip install'
        success = configure_python_environment(project_path)
        return TestResult("Setup", success, "Python environment ready.")

    def run_compilation(self, project_path: Path) -> TestResult:
        """For Python, 'compilation' means checking syntax. We use compileall."""
        name = "Compilation"
        print(f"  ⚙️ Compiling (syntax check) {project_path}...")
        try:
            # Run the 'compileall' module as a subprocess
            result = subprocess.run(
                [sys.executable, "-m", "compileall", "-q", str(project_path)],
                capture_output=True, text=True, check=True, timeout=10
            )
            return TestResult(name, True, "Syntax OK.")
        
        except subprocess.CalledProcessError as e:
            return TestResult(name, False, "Syntax error.", details={'error': e.stderr})
        except subprocess.TimeoutExpired:
            return TestResult(name, False, "Timeout during compilation.")

    def run_behavioral_tests(self, project_path: Path) -> TestResult:
        """Execute the unit test suite of the project using pytest."""
        name = "Unit Test Suite"
        print(f"  ⚙️ Executing 'pytest' in {project_path}...")
        try:
            # Usamos el ejecutable de Python actual para lanzar pytest
            # Esto asume que 'pytest' está disponible en el entorno.
            result = subprocess.run(
                [sys.executable, "-m", "pytest", str(project_path)],
                capture_output=True, text=True, timeout=60
            )
            
            # Pytest devuelve un código de salida 0 si todo pasa.
            if result.returncode == 0:
                return TestResult(name, True, "All unit tests passed.",
                                  details={"stdout": result.stdout})
            else:
                # Cualquier otro código (1, 2, 5) significa fallos o errores.
                return TestResult(name, False, "Some unit tests failed.",
                                  details={"stdout": result.stdout, "stderr": result.stderr})
        
        except subprocess.TimeoutExpired:
            return TestResult(name, False, "Timeout during test execution.")
        except Exception as e:
            return TestResult(name, False, f"Error executing pytest: {e}")
    
    
    def run_conformance_tests(self, 
                              project_path: Path, 
                              template_name: str,
                              context_data: Optional[dict[str, Any]] = None) -> TestResult:
        """Render a Jinja template, copy it to the project, and run it."""
        name = "Conformance Tests"
        print(f"  ⚙️ Rendering and executing conformance test ('{template_name}')...")
        
        target_filename = f"benchmark_conformance_test.py"
        target_path = project_path / target_filename

        try:
            # 1. Definir la ruta a las plantillas
            base_dir = Path(__file__).parent.parent # Sale a /benchmark
            template_dir = base_dir / "templates" / "python"

            # 2. Configurar el entorno (como en tu ejemplo)
            template_loader = jinja2.FileSystemLoader(searchpath=template_dir)
            jinja_environment = jinja2.Environment(
                loader=template_loader,
                trim_blocks=True,       # Buenas prácticas
                lstrip_blocks=True,      # Buenas prácticas
                extensions=['jinja2.ext.do']
            )

            # 3. Cargar la plantilla
            template = jinja_environment.get_template(template_name)
            
            # 4. Renderizarla con los datos
            rendered_test_code = template.render(context_data or {})
            
            # 5. Escribir el test renderizado en el proyecto
            # (Usando write_text que es más limpio que open/write)
            target_path.write_text(rendered_test_code, encoding="utf-8")

            # 6. Ejecutar Pytest SOLO en ese fichero
            result = subprocess.run(
                [sys.executable, "-m", "pytest", "-v", str(target_path)],
                capture_output=True, text=True, timeout=60
            )
            if result.returncode == 0:
                return TestResult(name, True, "Conformity test passed.",
                                  details={"stdout": result.stdout})
            else:
                return TestResult(name, False, "Conformity test failed.",
                                  details={"stdout": result.stdout, "stderr": result.stderr})
        
        except Exception as e:
            if isinstance(e, jinja2.TemplateNotFound):
                return TestResult(name, False, f"Template error: Not found '{template_name}' in {template_dir}")
            return TestResult(name, False, f"Error executing conformance test: {e}")

        finally:
            pass
            # 7. Limpiar (borrar el test generado)
            #if target_path.exists():
            #    os.remove(target_path)


    def analyze_code_structure(self, project_path: Path) -> dict:
        """Analyzes all .py files using AST to extract the structure (class names, etc.)."""
        #print(f"  ⚙️ Analyzing AST structure of {project_path}...")

        visitor = ClassFinder()

        total_loc = 0
        total_comment_lines = 0
        file_count = 0

        for py_file in project_path.rglob("*.py"):
            if "venv" in py_file.parts or ".venv" in py_file.parts: continue
            if "env" in py_file.parts or ".env" in py_file.parts: continue

            file_count += 1
            try:
                # Metric calculation
                content = py_file.read_text(encoding="utf-8")
                lines = content.splitlines()
                total_loc += len(lines)
                total_comment_lines += sum(1 for line in lines if line.strip().startswith('#'))

                # AST visitation
                module_path_str = _file_path_to_module_path(project_path, py_file)
                visitor.set_current_module(module_path_str)

                content = py_file.read_text(encoding="utf-8")
                tree = ast.parse(content, filename=str(py_file))
                visitor.visit(tree)
            except Exception as e:
                print(f"Advertencia: No se pudo parsear {py_file}. {e}")
        
        total_classes = len(visitor.class_info)
        total_methods = 0
        total_interfaces = 0
        total_complexity = 0
        
        for data in visitor.class_info.values():
            total_methods += len(data.get("methods", {}))
            if data.get("is_interface_heuristic", False):
                total_interfaces += 1
        
            methods_data = data.get("methods", {})
            total_methods += len(methods_data)
            
            # Sumar la complejidad de cada método
            for method_data in methods_data.values():
                branch_points = method_data.get("complexity", 0)
                total_complexity += (1 + branch_points)
                
        # 2. Número de clases "concretas" (no interfaces)
        concrete_classes = total_classes - total_interfaces

        avg_complexity = (total_complexity / total_methods) if total_methods > 0 else 0
        avg_methods_per_class = (total_methods / concrete_classes) if concrete_classes > 0 else 0

        # Devolvemos el diccionario de métricas completo
        return {
            "class_info": visitor.class_info,
            "metrics": {
                "file_count": file_count,
                "total_loc": total_loc,
                "comment_loc": total_comment_lines,
                "code_loc": total_loc - total_comment_lines,
                "total_classes": total_classes,
                "interface_count": total_interfaces,
                "concrete_class_count": concrete_classes,
                "total_methods": total_methods, # Sigue siendo útil para los promedios
                "total_complexity": total_complexity,
                "average_complexity": avg_complexity,
                "average_methods_per_class": avg_methods_per_class
            }
        }


def configure_python_environment(project_directory: str | Path, env_name: str = "env") -> bool:
    """
    Checks for requirements.txt first. If it exists, creates the env and installs dependencies.
    If it does not exist, the operation is skipped.

    :param project_directory: Root directory path of the project (str or Path).
    :param env_name: Name of the virtual environment directory (defaults to 'env').
    :return: True if the process completed successfully (or was skipped), False if an error occurred.
    """
    
    project_path = Path(project_directory)
    requirements_path = project_path / "requirements.txt"
    env_path = project_path / env_name

    # 1. PRIMARY CHECK: Check if requirements.txt exists
    if not requirements_path.is_file():
        print("  ➡️ requirements.txt not found. Skipping virtual environment setup and installation.")
        return True # The desired outcome (skip) was achieved successfully

    print(f"  📦 'requirements.txt' found. Proceeding with virtual environment setup.")

    # 2. Create the virtual environment if it doesn't exist
    if not env_path.exists():
        print(f"  ⚙️ Creating virtual environment at: {env_path}")
        try:
            # Create the venv
            subprocess.run([sys.executable, "-m", "venv", str(env_path)], check=True)
            print("    ✅ Virtual environment created successfully.")
        except subprocess.CalledProcessError as e:
            print(f"    ❌ Error creating virtual environment: {e}")
            return False
    else:
        print(f"  ✅ Virtual environment already exists at: {env_path}")
        
    # 3. Determine the path to the pip executable inside the VENV
    if sys.platform == "win32":
        pip_executable = env_path / "Scripts" / "pip.exe"
    else:
        pip_executable = env_path / "bin" / "pip"

    # 4. Install dependencies
    print("  🚀 Installing dependencies...")
    try:
        # Execute 'pip install' using the VENV's executable path
        install_command = [
            str(pip_executable), 
            "install", 
            "-r", 
            str(requirements_path)
        ]
        
        subprocess.run(install_command, check=True)
        print("  ✅ Dependencies installed successfully.")
        return True
    except subprocess.CalledProcessError as e:
        print(f"  ❌ Error installing dependencies. Command failed: {e}")
        return False


def _file_path_to_module_path(project_root: Path, file_path: Path) -> str:
    """
    Convierte una ruta de fichero (ej: /proj/src/utils.py)
    en una ruta de módulo (ej: src.utils).
    """
    # 1. Obtiene la ruta relativa: src/utils.py
    relative_path = file_path.relative_to(project_root)
    
    # 2. Quita la extensión .py: src/utils
    module_path = relative_path.with_suffix("")
    
    # 3. Si es __init__.py, apunta al directorio padre
    if module_path.name == "__init__":
        module_path = module_path.parent
        
    # 4. Convierte separadores de OS a puntos: src.utils
    return str(module_path).replace(os.path.sep, '.')