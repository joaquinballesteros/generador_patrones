from .base_pattern import BasePatternPrompt

class ObserverPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Observer\n"
            "Referencia conceptual: varios observadores se suscriben a cambios en un sujeto.\n"
            "ATENCIÓN:\n"
            "- Implementa Subject con alta/baja de observers.\n"
            "- Al menos dos observadores que reaccionan distinto.\n"
            "- Diferencia con un único callback.\n"
        )
