from .base_pattern import BasePatternPrompt

class TemplateMethodPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Template Method\n"
            "Referencia conceptual: la superclase define el esqueleto del algoritmo y delega pasos concretos.\n"
            "ATENCIÓN:\n"
            "- Clase base con el flujo fijo.\n"
            "- Dos subclases alterando pasos concretos.\n"
            "- Por qué esto estandariza el proceso.\n"
        )
