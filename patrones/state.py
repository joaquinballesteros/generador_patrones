from .base_pattern import BasePatternPrompt

class StatePatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: State\n"
            "Referencia conceptual: el objeto cambia su comportamiento según su estado actual; "
            "cada estado es un objeto con la misma interfaz (parecido a Strategy pero enfocado en estados internos).\n"
            "ATENCIÓN:\n"
            "- Implementa el 'Contexto' que delega en el estado actual.\n"
            "- Transición entre al menos dos estados.\n"
            "- Diferencia real con Strategy.\n"
        )
