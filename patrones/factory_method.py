from .base_pattern import BasePatternPrompt

class FactoryMethodPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Factory Method\n"
            "Referencia conceptual: delegar la creación de objetos a subclases especializadas.\n"
            "ATENCIÓN:\n"
            "- Diferencia con Simple Factory / Abstract Factory.\n"
            "- Caso donde añadir nueva familia de producto NO rompe el cliente.\n"
        )
