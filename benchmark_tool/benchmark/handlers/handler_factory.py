from pathlib import Path
from .base_handler import LanguageHandler
from .python_handler import PythonHandler
# from .java_handler import JavaHandler
# from .cpp_handler import CppHandler


class HandlerFactory:
    
    def get_handler(self, project_path: Path) -> LanguageHandler:
        """
        Inspecciona el proyecto descomprimido y devuelve el 
        handler apropiado.
        """
        print(f"Detectando lenguaje en {project_path}...")
        
        # Lógica de detección simple
        if (project_path / "requirements.txt").exists() or \
           any(project_path.glob("*.py")):
            print("Lenguaje detectado: Python")
            return PythonHandler()
            
        # if (project_path / "pom.xml").exists():
        #     print("Lenguaje detectado: Java")
        #     return JavaHandler()
        
        # if (project_path / "CMakeLists.txt").exists():
        #     print("Lenguaje detectado: C++")
        #     return CppHandler()

        raise ValueError(f"No se pudo determinar el lenguaje para {project_path}")