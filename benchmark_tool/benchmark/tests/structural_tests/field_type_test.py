from pathlib import Path
from typing import Any, Optional

from benchmark.core import TestResult
# Importar el resolvedor y los errores
from benchmark.core.mapping_resolver import resolve_fqcn, AmbiguityError
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class FieldTypeTest(BenchmarkTest):
    """
    Test estructural que verifica si un campo tiene un tipo compatible,
    comprobando la herencia y usando resolución de FQCN.
    """
    
    def __init__(self, class_name: str, field_name: str, expected_type: str):
        """
        :param class_name: Nombre SIMPLE de la clase (ej: "ShoppingCart").
        :param field_name: Nombre exacto del campo (ej: "_strategy").
        :param expected_type: Nombre SIMPLE del tipo esperado (ej: "IPaymentStrategy").
        """
        self.simple_class_name = class_name
        self.field_name = field_name
        self.simple_expected_type = expected_type
        super().__init__(name=f"Check Field Type: '{class_name}.{field_name}' is '{expected_type}'")

    def _check_inheritance(self, 
                           current_type_simple: Optional[str], 
                           target_type_simple: str, 
                           class_info: dict) -> bool:
        """
        Helper recursivo que comprueba si 'current_type_simple' es o hereda de
        'target_type_simple', usando 'class_info' (con claves FQCN) para la recursión.
        """
        if not current_type_simple:
            return False
        
        # 1. Comprobación directa
        if current_type_simple == target_type_simple:
            return True

        # 2. Comprobación recursiva
        try:
            # Resolver el tipo actual a FQCN para buscarlo en class_info
            current_type_fqcn = resolve_fqcn(class_info, current_type_simple)
            
            # Obtener sus bases (que son nombres simples)
            bases = class_info[current_type_fqcn].get("bases", [])
            
            for base_simple in bases:
                if self._check_inheritance(base_simple, target_type_simple, class_info):
                    return True
        except (KeyError, AmbiguityError):
            # Si el tipo no se puede resolver (ej: es un primitivo "int" o no está)
            # no podemos seguir esta rama de herencia.
            return False
            
        return False

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: dict[str, Any]
               ) -> TestResult:
        
        # 2. Obtener la información de clases
        class_info = metadata.get("class_info", {})

        try:
            # 3. Resolver la clase contenedora
            fqcn = resolve_fqcn(class_info, self.simple_class_name)
            
            # 4. Validar que el campo existe
            attributes = class_info[fqcn].get("attributes", {})
            if self.field_name not in attributes:
                return TestResult(self.name, False, f"Campo '{self.field_name}' NO encontrado en {fqcn}.")

            # 5. Extraer los tipos (asumimos que son nombres simples)
            attr_data = attributes[self.field_name]
            annotated_type = attr_data.get("annotated_type") # ej: "IPaymentStrategy"
            inferred_type = attr_data.get("inferred_type")   # ej: "CreditCardPayment"
            
            if not annotated_type and not inferred_type:
                return TestResult(self.name, False, "No se pudo determinar el tipo (ni anotado ni inferido).")

            # 6. Comprobar compatibilidad (la lógica clave)
            
            # Comprobar tipo anotado
            compatible_by_annotation = self._check_inheritance(
                annotated_type, self.simple_expected_type, class_info
            )
            
            # Comprobar tipo inferido
            compatible_by_inference = self._check_inheritance(
                inferred_type, self.simple_expected_type, class_info
            )

            if compatible_by_annotation or compatible_by_inference:
                details = f"Annotated: '{annotated_type}', Inferred: '{inferred_type}'"
                return TestResult(self.name, True, f"Tipo compatible con '{self.simple_expected_type}'.", details)
            else:
                details = f"Se esperaba '{self.simple_expected_type}'. "
                details += f"Annotated: '{annotated_type}', Inferred: '{inferred_type}'"
                return TestResult(self.name, False, "Tipo de campo incompatible.", details)

        except (KeyError, AmbiguityError) as e:
            # Captura si la CLASE (ej: "ShoppingCart") no se encuentra o es ambigua
            msg = f"No se pudo verificar el tipo de campo. Error al buscar la clase '{self.simple_class_name}': {e}"
            return TestResult(self.name, False, msg)