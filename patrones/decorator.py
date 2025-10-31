from .base_pattern import BasePatternPrompt

class DecoratorPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "Decorator"
       
    def pattern_header(self) -> str:
        return " "

    def pattern_input(self) -> str:
        return (
            "¿Cuál es la funcionalidad base que quieres decorar?\n"
            "- Ej: un DataSource que lee/escribe datos.\n"
            "¿Qué responsabilidades extra quieres poder encadenar dinámicamente?\n"
            "- Ej: compresión, cifrado, logging, cache...\n"
            "¿Quieres poder aplicar varios decoradores a la vez?"
        )
