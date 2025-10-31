from .base_pattern import BasePatternPrompt

class FactoryMethodPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "Factory Method"
       
    def pattern_header(self) -> str:
        return " "

    def pattern_input(self) -> str:
        return (
            "¿Qué tipo de 'producto' quieres crear por medio de la fábrica?\n"
            "- Ej: Notificador (Email/SMS/Push), Exportador (CSV/JSON/XML)...\n"
            "¿Cuál es la interfaz común que todos esos productos deben cumplir?\n"
            "¿Qué variantes concretas necesitas ahora?\n"
            "¿Quieres poder añadir nuevas variantes sin tocar el código del cliente?"
        )
