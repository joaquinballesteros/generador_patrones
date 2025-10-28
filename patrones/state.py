from .base_pattern import BasePatternPrompt

class StatePatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: State\n"
            "Referencia: el objeto cambia su comportamiento según su estado interno actual; cada estado "
            "implementa la misma interfaz (parecido a Strategy pero centrado en estados internos).\n"
            "ATENCIÓN:\n"
            "- Implementa el 'Contexto' que delega en el estado actual.\n"
            "- Transición entre al menos dos estados.\n"
            "- Diferencia real con Strategy.\n"
        )

    def pattern_input(self) -> str:
        return (
            "¿Cuál es el 'Contexto' cuyo comportamiento cambia con su estado interno?\n"
            "- Ej: Pedido ('Nuevo' -> 'Pagado' -> 'Enviado'), Conexión ('Abierta'/'Cerrada').\n"
            "Dame al menos 2 estados con nombre y qué hacen diferente.\n"
            "Explica cuándo cambia de un estado al otro."
        )
