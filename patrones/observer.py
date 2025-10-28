from .base_pattern import BasePatternPrompt

class ObserverPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Observer\n"
            "Referencia: varios observadores se suscriben a cambios en un sujeto.\n"
            "ATENCIÓN:\n"
            "- Implementa Subject con alta/baja de observers.\n"
            "- Al menos dos observadores que reaccionan distinto.\n"
            "- Diferencia con un único callback.\n"
        )

    def pattern_input(self) -> str:
        return (
            "¿Qué entidad es el 'Subject' que emite eventos?\n"
            "- Ej: Pedido, SensorTemperatura, GestorDeDescargas.\n"
            "¿Qué evento se notifica? (ej: 'estado del pedido cambió a ENVIADO')\n"
            "Dame dos tipos de observador distintos y qué hace cada uno cuando recibe la notificación.\n"
            "¿Necesitas alta/baja dinámica de observadores en runtime?"
        )
