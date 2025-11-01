import subprocess
import sys
import ast
from pathlib import Path

from benchmark.core import TestResult
from benchmark.handlers import LanguageHandler


class ClassFinder(ast.NodeVisitor):
    """
    Visitante de AST que recopila info de clases:
    - Clases base
    - Métodos
    - Atributos (de __init__ y de clase)
    """
    def __init__(self):
        self.class_info = {}

    def visit_ClassDef(self, node: ast.ClassDef):
        class_name = node.name
        base_names = [base.id for base in node.bases if isinstance(base, ast.Name)]
        
        class_data = {
            "bases": base_names,
            "attributes": [], # Para 'self.x' o 'x: int'
            "methods": []     # Para 'def my_method(...)'
        }
        self.class_info[class_name] = class_data

        # Iteramos manualmente el cuerpo de la clase (node.body)
        for item in node.body:
            if isinstance(item, ast.FunctionDef):
                # 1. Es un método
                class_data["methods"].append(item.name)
                
                # 2. Si es __init__, buscar atributos de instancia
                if item.name == "__init__":
                    self._find_init_attributes(item, class_data["attributes"])
            
            # 3. Atributo de clase con type hint: 'name: str'
            elif (isinstance(item, ast.AnnAssign) and 
                  isinstance(item.target, ast.Name)):
                attr_name = item.target.id
                if attr_name not in class_data["attributes"]:
                    class_data["attributes"].append(attr_name)
                    
            # 4. Atributo de clase simple: 'name = "value"'
            elif (isinstance(item, ast.Assign) and 
                  len(item.targets) == 1 and 
                  isinstance(item.targets[0], ast.Name)):
                attr_name = item.targets[0].id
                if attr_name not in class_data["attributes"]:
                    class_data["attributes"].append(attr_name)

        # No llamamos a generic_visit, ya que hemos iterado manualmente
        # el cuerpo de la clase.

    def _find_init_attributes(self, init_node: ast.FunctionDef, attributes_list: list):
        """Helper para buscar 'self.x' en el cuerpo de __init__."""
        for stmt in init_node.body:
            attr_name = None
            # Buscar 'self.x = ...' (ast.Assign)
            if (isinstance(stmt, ast.Assign) and len(stmt.targets) == 1 and
                isinstance(stmt.targets[0], ast.Attribute) and
                isinstance(stmt.targets[0].value, ast.Name) and
                stmt.targets[0].value.id == "self"):
                attr_name = stmt.targets[0].attr
            
            # Buscar 'self.x: type = ...' (ast.AnnAssign)
            elif (isinstance(stmt, ast.AnnAssign) and
                  isinstance(stmt.target, ast.Attribute) and
                  isinstance(stmt.target.value, ast.Name) and
                  stmt.target.value.id == "self"):
                attr_name = stmt.target.attr
            
            if attr_name and attr_name not in attributes_list:
                attributes_list.append(attr_name)


class PythonHandler(LanguageHandler):
    """Concrete strategy for handling Python projects."""
    
    def setup_environment(self, project_path: Path) -> TestResult:
        # Logic to create a virtual environment and run 'pip install'
        success = configure_python_environment(project_path)
        return TestResult("Setup", success, "Python environment ready.")

    def run_compilation(self, project_path: Path) -> TestResult:
        """For Python, 'compilation' means checking syntax. We use compileall."""
        print(f"  ⚙️ Compiling (syntax check) {project_path}...")
        try:
            # Run the 'compileall' module as a subprocess
            result = subprocess.run(
                [sys.executable, "-m", "compileall", "-q", str(project_path)],
                capture_output=True, text=True, check=True, timeout=10
            )
            return TestResult("Compilation", True, "Syntax OK.")
        
        except subprocess.CalledProcessError as e:
            return TestResult("Compilation", False, "Syntax error.", details={'error': e.stderr})
        except subprocess.TimeoutExpired:
            return TestResult("Compilation", False, "Timeout during compilation.")

    def run_behavioral_tests(self, project_path: Path) -> TestResult:
        # LLogic to run 'pytest' and parse the output
        pass

    def analyze_code_structure(self, project_path: Path) -> dict:
        """Analyzes all .py files using AST to extract the structure (class names, etc.)."""
        print(f"  ⚙️ Analyzing AST structure of {project_path}...")

        visitor = ClassFinder()

        for py_file in project_path.rglob("*.py"):
            try:
                content = py_file.read_text(encoding="utf-8")
                tree = ast.parse(content, filename=str(py_file))
                visitor.visit(tree)
            except Exception as e:
                print(f"Advertencia: No se pudo parsear {py_file}. {e}")
        
        return {
            "class_info": visitor.class_info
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
