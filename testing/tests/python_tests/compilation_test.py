import os
import importlib.util
from typing import Any
from abc import abstractmethod

from ..interfaces.test_interface import TestInterface


class CompilationTest(TestInterface):

    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def get_info(self) -> dict[Any, Any]:
        pass


def check_python_importability(module_name: str, module_path: str):
    """Intenta cargar el módulo Python para verificar importabilidad y sintaxis."""
    
    # 1. Definir la especificación del módulo
    file_path = os.path.join(module_path, f"{module_name}.py")
    if not os.path.exists(file_path):
        print(f"❌ Archivo principal {file_path} no encontrado.")
        return None
        
    spec = importlib.util.spec_from_file_location(module_name, file_path)
    if spec is None:
        print(f"❌ Importación fallida (especificación no válida).")
        return None
        
    # 2. Intentar cargar y ejecutar el módulo (donde fallaría la sintaxis)
    try:
        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)
        print(f"✅ Módulo '{module_name}' importable (sin errores de sintaxis/dependencia).")
        return module
    except SyntaxError as e:
        print(f"❌ ERROR de Sintaxis al importar '{module_name}': {e}")
        return None
    except ImportError as e:
        print(f"❌ ERROR de Importación (dependencias faltantes) en '{module_name}': {e}")
        return None
    except Exception as e:
        print(f"❌ ERROR inesperado durante la importación de '{module_name}': {e}")
        return None

# Ejemplo de uso (asumiendo que 'temp_submission/python' está en el path)
# module = check_python_importability("expression_tree", "temp_submission/python")
# if module:
#     # Aquí podrías empezar el chequeo estructural con el objeto 'module'
#     pass