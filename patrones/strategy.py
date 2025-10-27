from .base_pattern import BasePatternPrompt

class StrategyPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Strategy\n"
            "Referencia conceptual: encapsular algoritmos intercambiables detrás de la misma interfaz.\n"
            "ATENCIÓN:\n"
            "- Interfaz de estrategia, dos estrategias concretas y un contexto que las usa.\n"
            "- Explica por qué se evita el if/else gigante.\n"
        )
