from pathlib import Path
from typing import Any

from benchmark.core import TestResult
# Importar el resolvedor y los errores
from benchmark.core.mapping_resolver import resolve_fqcn, AmbiguityError
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class MethodExistsTest(BenchmarkTest):
    """Test estructural que verifica si una clase define un método, usando resolución de FQCN."""
    
    def __init__(self, class_name: str, method_name: str):
        """
        :param class_name: Nombre SIMPLE de la clase (ej: "ShoppingCart").
        :param method_name: Nombre exacto del método (ej: "checkout").
        """
        self.simple_name = class_name
        self.method_name = method_name
        super().__init__(name=f"Check Method: '{class_name}.{method_name}()'")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: dict[str, Any]
               ) -> TestResult:
        """Usa el 'metadata' para buscar la clase y verificar el método."""
        
        # 2. Obtener la información de clases (no llamar al handler)
        class_info = metadata.get("class_info", {})

        try:
            # 3. Resolver el nombre simple de la CLASE a FQCN
            fqcn = resolve_fqcn(class_info, self.simple_name)
            
            # 4. Obtener los métodos de esa clase específica
            found_methods = class_info[fqcn].get("methods", {}).keys()
            
            # 5. Comprobar si el método existe
            if self.method_name in found_methods:
                msg = f"Método '{self.method_name}()' encontrado en {fqcn}."
                result = TestResult(self.name, True, msg)
            else:
                msg = f"Método '{self.method_name}()' NO encontrado en '{self.simple_name}' (as: {fqcn})."
                if found_methods:
                    msg += f" (Métodos encontrados: {list(found_methods)})"
                result = TestResult(self.name, False, msg)

        except (KeyError, AmbiguityError) as e:
            # Captura si la CLASE no se encuentra o es ambigua
            msg = (f"No se pudo verificar el método. "
                   f"Error al buscar la clase '{self.simple_name}': {e}")
            result = TestResult(self.name, False, msg)
        
        return result