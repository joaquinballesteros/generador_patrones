from .base_pattern import BasePatternPrompt

class StatePatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "State"
       
    def pattern_header(self) -> str:
        return " "

    def pattern_input(self) -> str:
        return (
            "¿Cuál es el 'Contexto' cuyo comportamiento cambia con su estado interno?\n"
            "- Ej: Pedido ('Nuevo' -> 'Pagado' -> 'Enviado'), Conexión ('Abierta'/'Cerrada').\n"
            "Dame al menos 2 estados con nombre y qué hacen diferente.\n"
            "Explica cuándo cambia de un estado al otro."
        )
