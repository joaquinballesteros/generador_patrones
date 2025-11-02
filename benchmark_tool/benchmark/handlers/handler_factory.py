from pathlib import Path
from benchmark.handlers import (
    LanguageHandler, 
    PythonHandler, 
    JavaMavenHandler,
    JavaGenericHandler
)


class HandlerFactory:
    
    def get_handler(self, project_path: Path) -> LanguageHandler:
        """
        Inspecciona el proyecto descomprimido y devuelve el 
        handler apropiado.
        """
        print(f"⚙️ Detecting language in {project_path}...")
        
        # Lógica de detección simple
        if is_python_project(project_path):
            print("  ✅ Language detected: Python")
            return PythonHandler()
            
        if (project_path / "pom.xml").exists():
            print("  ✅ Language detected: Java (Maven)")
            return JavaMavenHandler()
        
        # 3. Fallback: Java Genérico (si vemos ficheros .java)
        if any(project_path.rglob("*.java")):
            print("  ✅ Language detected: Java (Generic - No Build System)")
            return JavaGenericHandler()
        #
        # if (project_path / "CMakeLists.txt").exists():
        #     print("Language detected: C++")
        #     return CppHandler()

        raise ValueError(f"  ❌ Could not determine language for {project_path}")
    

def is_python_project(project_path: str | Path) -> bool:
    """
    Detects if a given directory is likely a Python code project 
    by checking for common files, configuration, and directories.

    :param project_path: Path to the project directory (string or Path object).
    :return: True if it is likely a Python project, False otherwise.
    """
    # Ensure the path is a Path object
    project_path = Path(project_path)
    
    # Criteria 1: Key Dependency and Configuration Files
    # These files indicate project structure, dependencies, or packaging.
    key_files = [
        "requirements.txt",  # Standard dependency list
        "setup.py",          # Traditional setuptools packaging
        "setup.cfg",         # Configuration for setuptools
        "pyproject.toml",    # Modern packaging (Poetry, Flit)
        "Pipfile",           # Pipenv dependency manager
        "poetry.lock",       # Poetry lock file
        "manage.py",         # Common Django entry point
        "app.py",            # Common Flask/general script entry point
    ]
    
    # Criteria 2: Key Code Source Files (Check for any .py files)
    # Recursively check for any Python code files anywhere in the directory.
    has_python_files = any(project_path.glob("**/*.py"))
    
    # Criteria 3: Key Directories
    # These directories are often created by Python tools or virtual environments.
    key_directories = [
        ".venv",
        "venv",
        "env",
        "__pycache__",
        "site-packages" # Less common at root, but definitive
    ]
    
    # ------------------ Logic Execution ------------------
    
    # 1. Check for the existence of any key configuration/dependency file
    if any((project_path / filename).exists() for filename in key_files):
        return True
    
    # 2. Check for the presence of any .py file
    if has_python_files:
        return True

    # 3. Check for the existence of any key directory (e.g., virtual environment artifacts)
    if any((project_path / dir_name).is_dir() for dir_name in key_directories):
        return True
        
    # If none of the strong indicators are found, it's probably not a Python project
    return False
