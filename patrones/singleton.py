from .base_pattern import BasePatternPrompt

class SingletonPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Singleton\n"
            "Referencia: garantiza que exista una única instancia global.\n"
        )

    def pattern_input(self) -> str:
        return (
            "¿Qué servicio/gestor debería existir como instancia única?\n"
            "- Ej: ConfigManager, Logger global, Pool de conexiones.\n"
            "¿Debe ser seguro en multihilo?\n"
            "¿Necesitas poder reinicializarlo o inyectar un mock en tests?"
        )
