# Hereda de LanguageRelationChecker (implementando las verificaciones con Reflexión para Python)

class PythonRelationChecker(LanguageRelationChecker):
    
    # Este checker necesita importar dinámicamente el código del alumno
    def __init__(self, source_path, config, module):
        super().__init__(source_path, config)
        self.module = module # Módulo del alumno ya importado
        
    def _get_class(self, component_name):
        return getattr(self.module, component_name, None)

    def check_implements(self, component_name, interface_name):
        """Verifica issubclass(Concrete, Base) para la herencia/implementación de Python."""
        Concrete = self._get_class(component_name)
        Base = self._get_class(interface_name)
        
        return bool(Concrete and Base and inspect.isclass(Concrete) and issubclass(Concrete, Base))

    # ... check_contains_field_type es más complejo en Python (requiere más análisis de código) ...
    
    def check_has_method(self, component_name, method_name):
        """Verifica si la clase tiene un método (setter)."""
        Class = self._get_class(component_name)
        return bool(Class and inspect.isclass(Class) and hasattr(Class, method_name))