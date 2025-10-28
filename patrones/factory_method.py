from .base_pattern import BasePatternPrompt

class FactoryMethodPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Factory Method\n"
            "Referencia: delega la creación de objetos en subclases especializadas.\n"
            "ATENCIÓN:\n"
            "- Diferencia con Simple Factory / Abstract Factory.\n"
            "- Caso donde añadir nueva familia de producto NO rompe el cliente.\n"
        )

    def pattern_input(self) -> str:
        return (
            "¿Qué tipo de 'producto' quieres crear por medio de la fábrica?\n"
            "- Ej: Notificador (Email/SMS/Push), Exportador (CSV/JSON/XML)...\n"
            "¿Cuál es la interfaz común que todos esos productos deben cumplir?\n"
            "¿Qué variantes concretas necesitas ahora?\n"
            "¿Quieres poder añadir nuevas variantes sin tocar el código del cliente?"
        )
