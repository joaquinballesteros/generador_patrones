from typing import Any
from abc import ABC, abstractmethod


class TestInterface(ABC):

    @abstractmethod
    def execute(self):
        pass

    @abstractmethod
    def get_info(self) -> dict[Any, Any]:
        pass

