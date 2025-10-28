from .base_pattern import BasePatternPrompt

class StrategyPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Strategy\n"
            "Referencia: encapsular algoritmos intercambiables detrás de la misma interfaz.\n"
            "ATENCIÓN:\n"
            "- Interfaz de estrategia, dos estrategias concretas y un contexto que las usa.\n"
            "- Explica por qué evita if/else gigantes.\n"
        )

    def pattern_input(self) -> str:
        return (
            "¿Qué decisión/algoritmo debería poder cambiarse en caliente?\n"
            "- Ej: política de pricing, política de compresión, routing de peticiones.\n"
            "Dame al menos 2 estrategias concretas con nombres claros.\n"
            "¿Qué clase (Contexto) va a usar la estrategia y en qué momento elige cuál usar?"
        )
