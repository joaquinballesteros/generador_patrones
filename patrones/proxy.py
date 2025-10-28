from .base_pattern import BasePatternPrompt

class ProxyPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Proxy\n"
            "Referencia: un sustituto/controlador de acceso al objeto real.\n"
            "ATENCIÓN:\n"
            "- Ejemplos típicos: lazy loading, control de acceso, logging, caché, proxy remoto.\n"
            "- Muestra misma interfaz entre proxy y objeto real.\n"
        )

    def pattern_input(self) -> str:
        return (
            "¿Qué objeto real estás protegiendo o mediando?\n"
            "- Ej: servicio remoto caro, base de datos, API externa.\n"
            "¿Qué control debe ejercer el proxy?\n"
            "- Ej: cachear resultados, validar permisos, retrasar la creación real hasta el primer uso."
        )
