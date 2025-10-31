from abc import ABC, abstractmethod

class BasePatternPrompt(ABC):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        self.lang = lang
        self.contexto = contexto
        self.zip_mode = zip_mode
        self.pattern = None

    @staticmethod
    def base_instructions_markdown() -> str:
        return (
            "Actúa como un ingeniero senior experto en arquitectura de software.\n"
            "Quiero que generes una explicación clara y una implementación completa del patrón {self.pattern}.\n\n"
            "En la respuesta quiero SIEMPRE estas secciones:\n"
            "1. Descripción breve del patrón: problema que resuelve y cuándo usarlo.\n"
            "2. Participantes principales (interfaces / clases / structs) y responsabilidades.\n"
            "3. Implementación COMPLETA en el lenguaje indicado:\n"
            "   - Interfaces / clases base.\n"
            "   - Cada interfaz o clase separada en un fichero a parte.\n"
            "   - Ejemplo de uso ejecutable o demostrable.\n"
            "   - Comentarios en el código explicando por qué se hace así.\n"
            "4. Ventajas y limitaciones del patrón en ese lenguaje concreto.\n"
            "5. Buenas prácticas y errores típicos de principiantes.\n"
            "IMPORTANTE: TODO EL CÓDIGO DEBE ESTAR EXCLUSIVAMENTE en el lenguaje solicitado. "
            "No incluyas pseudocódigo ni otros lenguajes.\n"
        )

    def base_instructions_zip(self) -> str:
        return f"""
        Act as a code generator. Generate an implementation of the {self.pattern} design pattern in {self.lang}.

        IMPORTANT: Structure your response in JSON like this:

        {{
        "files": [
            {{
            "path": "{self.pattern}/file1.ext",
            "content": "code here"
            }},
            {{
            "path": "{self.pattern}/file2.ext",
            "content": "code here"
            }},
            {{
            "path": "{self.pattern}/file3.ext",
            "content": "code here"
            }}
            
        ]
        }}

        Provide only JSON, no explanations or extra text. Each interface or class should be in its own file.
        """

    @abstractmethod
    def pattern_header(self) -> str:
        pass

    @abstractmethod
    def pattern_input(self) -> str:
        pass

    def build_prompt(self) -> str:
        if self.zip_mode:
            return (
                self.base_instructions_zip()
                + "<p>"
                + self.pattern_header()
                + f"<p>Goal programming lenguaje: {self.lang}<p>"
                + "Project context:<p>"
                + (self.contexto or "(not adicional context)") + "<p>"
            )
        else:
            return (
                self.base_instructions_markdown()
                + self.pattern_header()
                + f"\nGoal programming lenguaje: {self.lang}\n"
                + "Contexto adicional del proyecto:\n"
                + (self.contexto or "(sin contexto adicional)") + "\n"
            )
