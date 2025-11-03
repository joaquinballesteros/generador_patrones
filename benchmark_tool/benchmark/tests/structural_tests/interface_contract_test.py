from pathlib import Path
from typing import Any

from benchmark.core import TestResult
# Importar el resolvedor y los errores
from benchmark.core.mapping_resolver import resolve_fqcn, AmbiguityError
from benchmark.tests import BenchmarkTest
from benchmark.handlers import LanguageHandler


class InterfaceContractTest(BenchmarkTest):
    """
    Test estructural que verifica la adherencia al contrato de la interfaz.
    Comprueba que todas las clases que heredan de una interfaz
    implementan un método específico con la MISMA firma.
    """
    
    def __init__(self, interface_class: str, interface_method: str) -> None:
        """
        :param interface_class: Nombre SIMPLE de la interfaz (ej: "IPaymentStrategy").
        :param interface_method: Nombre del método (ej: "pay").
        """
        self.interface_class = interface_class # Nombre simple
        self.interface_method = interface_method
        super().__init__(name=f"Check Interface Contract ({interface_class}.{interface_method})")

    def execute(self, 
                project_path: Path, 
                handler: LanguageHandler,
                metadata: dict[str, Any]
               ) -> TestResult:
        
        # 2. Obtener class_info (no llamar al handler)
        class_info = metadata.get("class_info", {})

        try:
            # 3. Encontrar la firma objetivo (resolviendo la interfaz primero)
            
            # Resolver el nombre simple de la interfaz a FQCN
            interface_fqcn = resolve_fqcn(class_info, self.interface_class)
            
            if self.interface_method in class_info[interface_fqcn].get("methods", {}):
                target_signature = class_info[interface_fqcn]["methods"][self.interface_method]["args"]
            else:
                msg = f"Método '{self.interface_method}' NO encontrado en la interfaz '{self.interface_class}' (as: {interface_fqcn})."
                return TestResult(self.name, False, msg)

        except (KeyError, AmbiguityError) as e:
            # Captura si la INTERFAZ no se encuentra o es ambigua
            msg = f"No se pudo verificar el contrato. Error al buscar la interfaz '{self.interface_class}': {e}"
            return TestResult(self.name, False, msg)

        # 4. Buscar todas las clases que heredan y comparar
        failed_classes_details = [] 
        passed_classes_names = []

        for class_name_fqcn, data in class_info.items():
            # class_name_fqcn es el FQCN (ej: "com.project.CreditCardPayment")
            
            if class_name_fqcn == interface_fqcn:
                continue # No te compares contigo mismo

            # ¿Esta clase implementa la interfaz?
            # Comprueba si el nombre SIMPLE de la interfaz está en la lista de 'bases'
            if self.interface_class in data.get("bases", []):
                
                # a) ¿Tiene el método?
                if self.interface_method not in data.get("methods", {}):
                    failed_classes_details.append(f"{class_name_fqcn} (falta el método)")
                    continue

                # b) ¿Coincide la firma?
                concrete_signature = data["methods"][self.interface_method]["args"]
                if concrete_signature == target_signature:
                    passed_classes_names.append(class_name_fqcn)
                else:
                    failed_classes_details.append(
                        f"{class_name_fqcn} (firma: {concrete_signature}, se esperaba: {target_signature})"
                    )

        # 5. Evaluar el resultado (lógica sin cambios)
        total_checked = len(passed_classes_names) + len(failed_classes_details)
        if total_checked == 0:
            result = TestResult(self.name, False, "No se encontraron clases concretas que implementen la interfaz.")
        elif len(failed_classes_details) > 0:
            msg = (f"Contrato ROTO. {len(passed_classes_names)}/{total_checked} clases OK. "
                   f"Fallos: {', '.join(failed_classes_details)}")
            result = TestResult(self.name, False, msg, details={"passes": passed_classes_names, "failures": failed_classes_details})
        else:
            msg = (f"Contrato verificado. {len(passed_classes_names)}/{total_checked} clases OK: "
                   f"{', '.join(passed_classes_names)}")
            result = TestResult(self.name, True, msg, details={"passes": passed_classes_names})
        
        return result