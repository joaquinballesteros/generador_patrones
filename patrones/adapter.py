from .base_pattern import BasePatternPrompt

class AdapterPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "Adapter"
       
    def pattern_header(self) -> str:
        return " "

    def pattern_input(self) -> str:
        return (
            "¿Cuál es la interfaz que tu código espera usar? (métodos esperados y sus nombres)\n"
            "¿Qué librería/clase legacy quieres reutilizar sin tocar?\n"
            "¿En qué no encajan? (nombres distintos, firma distinta, tipos de datos distintos)"
        )
