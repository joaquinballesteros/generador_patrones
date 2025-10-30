from .base_pattern import BasePatternPrompt

class StrategyPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pat = "Strategy"
       
    def pattern_header(self) -> str:
        return " "
    def pattern_input(self) -> str:
        return (
            "¿Qué decisión/algoritmo debería poder cambiarse en caliente?\n"
            "- Ej: política de pricing, política de compresión, routing de peticiones.\n"
            "Dame al menos 2 estrategias concretas con nombres claros.\n"
            "¿Qué clase (Contexto) va a usar la estrategia y en qué momento elige cuál usar?"
        )
