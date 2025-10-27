from .base_pattern import BasePatternPrompt

class AdapterPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Adapter\n"
            "Referencia conceptual: envolver una clase existente con una interfaz esperada por el cliente.\n"
            "ATENCIÓN:\n"
            "- Enseña interfaz objetivo, clase legacy e implementa el adaptador.\n"
            "- Ejemplo típico: integrar una librería externa en tu API interna.\n"
        )
