from .base_pattern import BasePatternPrompt

class ProxyPatternPrompt(BasePatternPrompt):
    def pattern_header(self) -> str:
        return (
            "\nPatrón: Proxy\n"
            "Referencia conceptual: un sustituto/controlador de acceso al objeto real.\n"
            "ATENCIÓN:\n"
            "- Ejemplos: lazy loading, control de acceso, logging, caché, proxy remoto.\n"
            "- Muestra misma interfaz entre proxy y objeto real.\n"
        )
