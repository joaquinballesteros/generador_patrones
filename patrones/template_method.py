from .base_pattern import BasePatternPrompt

class TemplateMethodPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Template Method\n"
            "Referencia: la superclase define el esqueleto del algoritmo y delega pasos concretos a subclases.\n"
            "ATENCIÓN:\n"
            "- Clase base con el flujo fijo.\n"
            "- Dos subclases alterando pasos.\n"
            "- Por qué esto estandariza el proceso.\n"
        )

    def pattern_input(self) -> str:
        return (
            "Descríbeme el flujo fijo paso a paso (el algoritmo general).\n"
            "¿Qué pasos deberían ser personalizables por cada subclase?\n"
            "Dame 2 variantes concretas (subclases) y qué cambia cada una en esos pasos opcionales."
        )
