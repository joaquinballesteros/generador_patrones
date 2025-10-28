from .base_pattern import BasePatternPrompt

class DecoratorPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Decorator\n"
            "Referencia: añadir responsabilidades dinámicamente sin herencia rígida.\n"
            "ATENCIÓN:\n"
            "- Interfaz común, componente base y decoradores apilables.\n"
            "- Diferencia con subclases infinitas.\n"
        )

    def pattern_input(self) -> str:
        return (
            "¿Cuál es la funcionalidad base que quieres decorar?\n"
            "- Ej: un DataSource que lee/escribe datos.\n"
            "¿Qué responsabilidades extra quieres poder encadenar dinámicamente?\n"
            "- Ej: compresión, cifrado, logging, cache...\n"
            "¿Quieres poder aplicar varios decoradores a la vez?"
        )
