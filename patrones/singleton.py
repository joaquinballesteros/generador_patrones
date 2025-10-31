from .base_pattern import BasePatternPrompt

class SingletonPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "Singleton"
       
    def pattern_header(self) -> str:
        return " "

    def pattern_input(self) -> str:
        return (
            "¿Qué servicio/gestor debería existir como instancia única?\n"
            "- Ej: ConfigManager, Logger global, Pool de conexiones.\n"
            "¿Debe ser seguro en multihilo?\n"
            "¿Necesitas poder reinicializarlo o inyectar un mock en tests?"
        )
