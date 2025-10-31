import os
import importlib.util
import inspect
import re

class StructuralChecker:
    """Verifica si la estructura del patrón Strategy está aplicada en el código."""
    
    def __init__(self, config):
        self.config = config
        self.strategy_interface_name = config['required_components']['Strategy_Interface']['name']
        self.context_name = config['required_components']['Context']['name']
        self.concrete_strategies = config['required_components']['Concrete_Strategies']

    # --- Métodos de Ayuda Genéricos ---

    def _check_file_exists(self, path, filename):
        """Comprueba si un archivo clave existe."""
        filepath = os.path.join(path, filename)
        if os.path.exists(filepath):
            return True
        print(f"❌ Archivo clave '{filename}' NO encontrado.")
        return False
        
    # --- Verificación Específica de JAVA (Análisis de Código Fuente) ---
    
    def check_java_structure(self, base_path):
        """Verifica la existencia de clases y el uso de la interfaz en Java."""
        print("\n--- Java: Comprobación Estructural (Strategy) ---")
        lang_config = self.config['languages']['java']
        source_path = os.path.join(base_path, lang_config['source_dir'])
        all_passed = True
        
        # 1. Comprobar Interfaz Base
        interface_file = f"{self.strategy_interface_name}.java"
        if not self._check_file_exists(source_path, interface_file):
            all_passed = False

        # 2. Comprobar Clase Contexto (y composición con regex)
        context_file = f"{self.context_name}.java"
        if self._check_file_exists(source_path, context_file):
            # Usar regex para una comprobación básica de composición (campo de tipo StrategyInterface)
            with open(os.path.join(source_path, context_file), 'r') as f:
                content = f.read()
                # Expresión regular para buscar 'Tipo nombre;' donde Tipo es el nombre de la interfaz
                pattern = re.compile(rf'\b{self.strategy_interface_name}\b\s+\w+;')
                if pattern.search(content):
                    print("✅ Contexto: Composición de Estrategia verificada (Regex).")
                else:
                    print("❌ Contexto: NO se encontró un campo de tipo Strategy Interface.")
                    all_passed = False
        else:
            all_passed = False

        # 3. Comprobar Estrategias Concretas (Existencia e Implementación con regex)
        for strategy in self.concrete_strategies:
            strategy_file = f"{strategy['name']}.java"
            if self._check_file_exists(source_path, strategy_file):
                # Verificar que la clase implementa la interfaz (implementación/herencia)
                with open(os.path.join(source_path, strategy_file), 'r') as f:
                    content = f.read()
                    # Buscar 'class X implements Y' donde Y es el nombre de la interfaz
                    if re.search(rf'class\s+{strategy["name"]}\s+implements\s+{self.strategy_interface_name}\b', content):
                        print(f"✅ Strategy {strategy['name']}: Implementación verificada (Regex).")
                    else:
                        print(f"❌ Strategy {strategy['name']}: No implementa la interfaz {self.strategy_interface_name}.")
                        all_passed = False
            else:
                all_passed = False
                
        return all_passed

    # --- Verificación Específica de PYTHON (Reflexión/Inspect) ---

    def check_python_structure(self, base_path):
        """Verifica la herencia y la existencia de clases en Python usando inspect."""
        print("\n--- Python: Comprobación Estructural (Strategy) ---")
        lang_config = self.config['languages']['python']
        source_path = os.path.join(base_path, lang_config['source_dir'])
        all_passed = True
        
        # 1. Preparar la importación del código del alumno
        import sys
        sys.path.append(source_path)
        module_name = lang_config['main_module'] # Ej: expression_tree
        
        try:
            # Importar el módulo principal para obtener acceso a las clases
            spec = importlib.util.spec_from_file_location(module_name, os.path.join(source_path, f"{module_name}.py"))
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)

            # Obtener las clases clave del módulo
            StrategyBase = getattr(module, self.strategy_interface_name, None)
            ContextClass = getattr(module, self.context_name, None)
            
            # 2. Comprobar Estrategias Concretas (Herencia)
            for strategy in self.concrete_strategies:
                ConcreteStrategy = getattr(module, strategy['name'], None)
                if ConcreteStrategy and StrategyBase and inspect.isclass(ConcreteStrategy):
                    if issubclass(ConcreteStrategy, StrategyBase):
                        print(f"✅ Strategy {strategy['name']}: Herencia de la base verificada.")
                    else:
                        print(f"❌ Strategy {strategy['name']}: No hereda de {self.strategy_interface_name}.")
                        all_passed = False
                else:
                    print(f"❌ Strategy {strategy['name']} o Base NO encontrada.")
                    all_passed = False
            
            # 3. Comprobar Clase Contexto (Existencia y método setter)
            if ContextClass and inspect.isclass(ContextClass):
                print("✅ Contexto: Clase Contexto encontrada.")
                if hasattr(ContextClass, 'set_strategy'):
                    print("✅ Contexto: Método 'set_strategy' encontrado.")
                else:
                    print("❌ Contexto: Método 'set_strategy' NO encontrado.")
                    all_passed = False
            else:
                 print("❌ Clase Contexto NO encontrada.")
                 all_passed = False
                 
        except ImportError as e:
            print(f"❌ Python: Fallo Estructural (Sintaxis/Importación). {e}")
            all_passed = False
        except Exception as e:
            print(f"❌ Python: Error de Reflexión/Ejecución. {e}")
            all_passed = False
            
        return all_passed