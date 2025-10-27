from .base_pattern import BasePatternPrompt

class SingletonPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Singleton\n"
            "Referencia conceptual: garantiza que haya exactamente una instancia accesible globalmente.\n"
            "ATENCIÓN:\n"
            "- Explica implicaciones para testeo, acoplamiento global y mocking.\n"
            "- Muestra variante thread-safe si aplica al lenguaje.\n"
        )
