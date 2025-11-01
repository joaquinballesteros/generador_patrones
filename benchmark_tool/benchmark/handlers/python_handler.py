import subprocess
import sys
import ast
from pathlib import Path

from benchmark.core import TestResult
from benchmark.handlers import LanguageHandler


class ClassFinder(ast.NodeVisitor):
    """
    Un visitante de AST que recopila información de las clases, 
    incluyendo sus clases base.
    """
    def __init__(self):
        # Almacenará: 
        # { 
        #   "ClassName": {"bases": ["Base1", "Base2"]},
        #   "OtherClass": {"bases": []}
        # }
        self.class_info = {}

    def visit_ClassDef(self, node: ast.ClassDef):
        class_name = node.name
        
        # Extraemos los nombres de las clases base
        # node.bases es una lista de nodos. Nos interesan los ast.Name
        # Ej: class MiClase(Base1, Base2): ...
        base_names = []
        for base in node.bases:
            if isinstance(base, ast.Name):
                base_names.append(base.id)
            # Ojo: esto no captura herencia de módulos (ej: mod.Base)
            # pero es un excelente punto de partida.
        
        self.class_info[class_name] = {"bases": base_names}
        
        # Continuamos visitando por si hay clases anidadas
        self.generic_visit(node)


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
                with open(py_file, "r", encoding="utf-8") as f:
                    content = f.read()
                    tree = ast.parse(content, filename=str(py_file))
                    visitor.visit(tree)
            except Exception as e:
                print(f"Advertencia: No se pudo parsear {py_file}. {e}")
        
        # Devolvemos la nueva estructura de datos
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
