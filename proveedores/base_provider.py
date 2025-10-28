from abc import ABC, abstractmethod

class BaseProvider(ABC):
    def __init__(self, model: str, temperature: float = 0.2):
        self.model = model
        self.temperature = temperature

    @abstractmethod
    def invoke(self, prompt: str) -> str:
        pass
