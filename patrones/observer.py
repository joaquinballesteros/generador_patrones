from .base_pattern import BasePatternPrompt

class ObserverPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "Observer"
       
    def pattern_header(self) -> str:
        return " "

    def pattern_input(self) -> str:
        return (
            "¿Qué entidad es el 'Subject' que emite eventos?\n"
            "- Ej: Pedido, SensorTemperatura, GestorDeDescargas.\n"
            "¿Qué evento se notifica? (ej: 'estado del pedido cambió a ENVIADO')\n"
            "Dame dos tipos de observador distintos y qué hace cada uno cuando recibe la notificación.\n"
            "¿Necesitas alta/baja dinámica de observadores en runtime?"
        )
