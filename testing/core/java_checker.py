# Hereda de LanguageRelationChecker (implementando las verificaciones con Regex para Java)

class JavaRelationChecker(LanguageRelationChecker):
    
    def check_implements(self, component_name, interface_name):
        """Verifica 'class X implements Y' o 'class X extends Y'."""
        content = self._get_file_content(component_name, ".java")
        if not content: return False
        
        # Regex para 'implements InterfaceName' o 'extends ClassName'
        pattern = re.compile(rf'class\s+{component_name}\s+(?:implements|extends)\s+.*?\b{interface_name}\b')
        return bool(pattern.search(content))
        
    def check_contains_field_type(self, component_name, field_type):
        """Verifica que el Contexto tiene un campo de tipo Strategy Interface."""
        content = self._get_file_content(component_name, ".java")
        if not content: return False
        
        # Regex para 'Tipo nombre;' donde Tipo es el nombre del campo
        pattern = re.compile(rf'\b(private|protected|public)\s+.*?\b{field_type}\b\s+\w+;')
        return bool(pattern.search(content))
        
    # ... check_has_method también se implementa con Regex ...