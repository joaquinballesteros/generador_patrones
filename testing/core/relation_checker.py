# Nuevo módulo para manejar la lógica de bajo nivel por lenguaje

class LanguageRelationChecker:
    """Clase base abstracta para verificadores de relaciones por lenguaje."""
    
    def __init__(self, source_path, config):
        self.source_path = source_path
        self.config = config
        self.interface_name = config['required_roles']['StrategyInterface']
        self.context_name = config['required_roles']['Context']
        
    def _get_file_content(self, component_name, extension):
        """Ayuda para leer el contenido del archivo."""
        filepath = os.path.join(self.source_path, f"{component_name}{extension}")
        if os.path.exists(filepath):
            with open(filepath, 'r') as f:
                return f.read()
        return None

    def check_implements(self, component_name, interface_name):
        """Verifica si el componente_name IMPLEMENTA/HEREDA de interface_name."""
        raise NotImplementedError
        
    def check_contains_field_type(self, component_name, field_type):
        """Verifica si component_name tiene un campo miembro de tipo field_type (Composición)."""
        raise NotImplementedError
        
    def check_has_method(self, component_name, method_name):
        """Verifica si component_name tiene un método con el nombre method_name."""
        raise NotImplementedError