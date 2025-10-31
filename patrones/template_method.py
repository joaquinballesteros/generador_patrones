from .base_pattern import BasePatternPrompt

class TemplateMethodPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "Template Method"
       
    def pattern_header(self) -> str:
        return " "

    def pattern_input(self) -> str:
        return (
            "Descríbeme el flujo fijo paso a paso (el algoritmo general).\n"
            "¿Qué pasos deberían ser personalizables por cada subclase?\n"
            "Dame 2 variantes concretas (subclases) y qué cambia cada una en esos pasos opcionales."
        )
