from .base_pattern import BasePatternPrompt

class ProxyPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "Proxy"
       
    def pattern_header(self) -> str:
        return " "

    def pattern_input(self) -> str:
        return (
            "¿Qué objeto real estás protegiendo o mediando?\n"
            "- Ej: servicio remoto caro, base de datos, API externa.\n"
            "¿Qué control debe ejercer el proxy?\n"
            "- Ej: cachear resultados, validar permisos, retrasar la creación real hasta el primer uso."
        )
