from .base_pattern import BasePatternPrompt

class AdapterPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Adapter\n"
            "Referencia: envolver una clase existente con la interfaz que el cliente espera.\n"
            "ATENCIÓN:\n"
            "- Enseña interfaz objetivo, clase legacy/external e implementa el adaptador.\n"
            "- Ejemplo típico: integrar librería externa en tu API interna.\n"
        )

    def pattern_input(self) -> str:
        return (
            "¿Cuál es la interfaz que tu código espera usar? (métodos esperados y sus nombres)\n"
            "¿Qué librería/clase legacy quieres reutilizar sin tocar?\n"
            "¿En qué no encajan? (nombres distintos, firma distinta, tipos de datos distintos)"
        )
