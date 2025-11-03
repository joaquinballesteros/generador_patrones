from pathlib import Path
from typing import Any, Dict

from benchmark.core import TestResult
# Importar el resolvedor y los errores
from benchmark.core.mapping_resolver import resolve_fqcn, AmbiguityError
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class ClassInheritsTest(BenchmarkTest):
    """
    Test estructural que verifica si una clase hereda (directamente) de otra,
    usando resolución de FQCN.
    """
    
    def __init__(self, child_class: str, parent_class: str):
        """
        :param child_class: Nombre SIMPLE de la clase hija (ej: "CreditCardPayment")
        :param parent_class: Nombre SIMPLE de la clase base (ej: "IPaymentStrategy")
        """
        # Guardamos los nombres simples del JSON
        self.simple_child_name = child_class
        self.simple_parent_name = parent_class
        super().__init__(name=f"Check Inheritance: '{child_class}' -> '{parent_class}'")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: Dict[str, Any]) -> TestResult:
        """
        Usa el 'metadata' para buscar la clase hija y verificar su herencia.
        """
        
        # 1. Obtener la información de clases
        class_info = metadata.get("class_info", {})

        try:
            # 2. Resolver el nombre simple de la clase HIJA a FQCN
            child_fqcn = resolve_fqcn(class_info, self.simple_child_name)
            
            # 3. Obtener su lista de clases base
            # (Los handlers almacenan nombres simples en la lista 'bases')
            found_bases = class_info[child_fqcn].get("bases", [])

            # 4. Comprobar si el nombre simple del PADRE está en la lista
            if self.simple_parent_name in found_bases:
                msg = f"Herencia confirmada: {child_fqcn} -> {self.simple_parent_name}"
                return TestResult(self.name, True, msg)
            else:
                msg = (f"Clase '{self.simple_child_name}' (as: {child_fqcn}) "
                       f"NO hereda de '{self.simple_parent_name}'.")
                if found_bases:
                    msg += f" (Bases encontradas: {found_bases})"
                else:
                    msg += " (No se encontraron clases base)"
                return TestResult(self.name, False, msg)

        except (KeyError, AmbiguityError) as e:
            # Captura si la clase HIJA no se encuentra o es ambigua
            msg = (f"No se pudo verificar la herencia. "
                   f"Error al buscar la clase hija '{self.simple_child_name}': {e}")
            return TestResult(self.name, False, msg)