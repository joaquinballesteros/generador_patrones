"""
proveedores/base_provider.py
Clase base abstracta para proveedores LLM.
"""

from abc import ABC, abstractmethod

class BaseProvider(ABC):
    def __init__(self, model: str, temperature: float = 0.2):
        self.model = model
        self.temperature = temperature

    @abstractmethod
    def invoke(self, prompt: str) -> str:
        """ Ejecuta el LLM con el prompt y devuelve texto de respuesta. """
        pass
