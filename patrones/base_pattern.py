"""
patrones/base_pattern.py
Clase base abstracta para generadores de prompt de patrones.
Soporta dos modos:
 - markdown_mode (explicación didáctica)
 - zip_mode (generar proyecto descargable en JSON)
"""

from abc import ABC, abstractmethod

class BasePatternPrompt(ABC):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        self.lang = lang
        self.contexto = contexto
        self.zip_mode = zip_mode

    @staticmethod
    def base_instructions_markdown() -> str:
        return (
            "Actúa como un ingeniero senior experto en arquitectura de software.\n"
            "Quiero que generes una explicación clara y una implementación completa del patrón solicitado.\n\n"
            "En la respuesta quiero SIEMPRE estas secciones:\n"
            "1. Descripción breve del patrón: problema que resuelve y cuándo usarlo.\n"
            "2. Participantes principales (interfaces / clases / structs) y responsabilidades.\n"
            "3. Implementación COMPLETA en el lenguaje indicado:\n"
            "   - Interfaces / clases base.\n"
            "   - Al menos dos implementaciones concretas cuando tenga sentido.\n"
            "   - Ejemplo de uso ejecutable o demostrable.\n"
            "   - Comentarios en el código explicando por qué se hace así.\n"
            "4. Ventajas y limitaciones del patrón en ese lenguaje concreto.\n"
            "5. Buenas prácticas y errores típicos de principiantes.\n"
            "IMPORTANTE: TODO EL CÓDIGO DEBE ESTAR EXCLUSIVAMENTE en el lenguaje solicitado. "
            "No incluyas pseudocódigo ni otros lenguajes.\n"
        )

    @staticmethod
    def base_instructions_zip() -> str:
        return (
            "Actúa como generador de código.\n"
            "Crea una implementación lista para compilar/ejecutar del patrón de diseño solicitado, "
            "en el lenguaje objetivo indicado.\n"
            "Quiero un pequeño proyecto funcional con todas las clases/archivos necesarios y un ejemplo mínimo ejecutable.\n\n"
            "SALIDA ESTRICTA (IMPORTANTE): Devuelve ÚNICAMENTE un objeto JSON válido, con este formato EXACTO:\n"
            "{\n"
            '  "files":[\n'
            '    {"path":"<ruta/archivo1>", "content":"<contenido completo del archivo 1>"},\n'
            '    {"path":"<ruta/archivo2>", "content":"<contenido completo del archivo 2>"}\n'
            "  ],\n"
            '  "readme":"Instrucciones para compilar/ejecutar el proyecto."\n'
            "}\n\n"
            "REGLAS CRÍTICAS:\n"
            "- No incluyas NINGÚN texto fuera del JSON.\n"
            "- No uses Markdown.\n"
            "- Escapa las comillas dentro de las cadenas si es necesario para mantener JSON válido.\n"
            "- TODO el código debe ser EXCLUSIVAMENTE en el lenguaje solicitado.\n"
        )

    @abstractmethod
    def pattern_header(self) -> str:
        """Texto específico del patrón: descripción, advertencias, etc."""
        pass

    def build_prompt(self) -> str:
        """
        Construye el prompt final en función del modo.
        """
        if self.zip_mode:
            return (
                self.base_instructions_zip()
                + "\n"
                + self.pattern_header()
                + f"\nLenguaje objetivo: {self.lang}\n"
                + "Contexto del proyecto:\n"
                + (self.contexto or "(sin contexto adicional)") + "\n"
            )
        else:
            return (
                self.base_instructions_markdown()
                + self.pattern_header()
                + f"\nLenguaje objetivo: {self.lang}\n"
                + "Contexto adicional del proyecto:\n"
                + (self.contexto or "(sin contexto adicional)") + "\n"
            )
