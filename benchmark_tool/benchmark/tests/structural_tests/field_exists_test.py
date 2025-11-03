from pathlib import Path
from typing import Any

from benchmark.core import TestResult
# Importar el resolvedor y los errores
from benchmark.core.mapping_resolver import resolve_fqcn, AmbiguityError
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class FieldExistsTest(BenchmarkTest):
    """
    Test estructural que comprueba si una clase tiene un atributo específico,
    usando resolución de FQCN.
    """
    
    def __init__(self, class_name: str, field_name: str):
        """
        :param class_name: Nombre SIMPLE de la clase (ej: "ShoppingCart").
        :param field_name: Nombre exacto del campo (ej: "_strategy").
        """
        self.simple_name = class_name
        self.field_name = field_name
        super().__init__(name=f"Check Field: '{class_name}.{field_name}'")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: dict[str, Any]
               ) -> TestResult:
        """Usa el 'metadata' para buscar la clase y verificar el campo."""
        
        # 2. Obtener la información de clases (no llamar al handler)
        class_info = metadata.get("class_info", {})

        try:
            # 3. Resolver el nombre simple de la CLASE a FQCN
            fqcn = resolve_fqcn(class_info, self.simple_name)
            
            # 4. Obtener los atributos de esa clase específica
            found_fields = class_info[fqcn].get("attributes", {}).keys()
            
            # 5. Comprobar si el campo existe
            if self.field_name in found_fields:
                msg = f"Campo '{self.field_name}' encontrado en {fqcn}."
                result = TestResult(self.name, True, msg)
            else:
                msg = f"Campo '{self.field_name}' NO encontrado en '{self.simple_name}' (as: {fqcn})."
                if found_fields:
                    msg += f" (Campos encontrados: {list(found_fields)})"
                result = TestResult(self.name, False, msg)

        except (KeyError, AmbiguityError) as e:
            # Captura si la CLASE no se encuentra o es ambigua
            msg = (f"No se pudo verificar el campo. "
                   f"Error al buscar la clase '{self.simple_name}': {e}")
            result = TestResult(self.name, False, msg)
        
        return result