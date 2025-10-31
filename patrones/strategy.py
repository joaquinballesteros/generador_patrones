from .base_pattern import BasePatternPrompt

class StrategyPatternPrompt(BasePatternPrompt):
    def __init__(self, lang: str, contexto: str, zip_mode: bool = False):
        super().__init__(lang, contexto, zip_mode)
        self.pattern = "Strategy"
       
    def pattern_header(self) -> str:
        return " "
    def pattern_input(self) -> str:
        return (
            "Strategy pattern is used to implement the various classification methods for patients with cancer. "
        )
