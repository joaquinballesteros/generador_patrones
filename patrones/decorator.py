from .base_pattern import BasePatternPrompt

class DecoratorPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Decorator\n"
            "Referencia conceptual: añadir responsabilidades dinámicamente sin herencia rígida.\n"
            "ATENCIÓN:\n"
            "- Interfaz común, componente base y decoradores apilables.\n"
            "- Explica diferencia con subclases infinitas.\n"
        )
