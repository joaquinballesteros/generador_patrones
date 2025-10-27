"""
patrones/factory.py
Factoría que devuelve un prompt listo para enviar al LLM.
"""

from .singleton import SingletonPatternPrompt
from .factory_method import FactoryMethodPatternPrompt
from .adapter import AdapterPatternPrompt
from .decorator import DecoratorPatternPrompt
from .proxy import ProxyPatternPrompt
from .strategy import StrategyPatternPrompt
from .observer import ObserverPatternPrompt
from .template_method import TemplateMethodPatternPrompt
from .state import StatePatternPrompt
from .base_pattern import BasePatternPrompt

def build_prompt_for_pattern(pattern_key: str, lang: str, contexto_extra: str, zip_mode: bool=False) -> str:
    mapping = {
        "Singleton": SingletonPatternPrompt,
        "Factory Method": FactoryMethodPatternPrompt,
        "Adapter": AdapterPatternPrompt,
        "Decorator": DecoratorPatternPrompt,
        "Proxy": ProxyPatternPrompt,
        "Strategy": StrategyPatternPrompt,
        "Observer": ObserverPatternPrompt,
        "Template Method": TemplateMethodPatternPrompt,
        "State": StatePatternPrompt,
    }

    prompt_class = mapping.get(pattern_key)

    if prompt_class is None:
        class GenericPatternPrompt(BasePatternPrompt):
            def pattern_header(self_inner) -> str:
                return (
                    f"\nPatrón: {pattern_key}\n"
                    "ATENCIÓN:\n"
                    "- No hay plantilla específica interna para este patrón.\n"
                    "- Describe piezas típicas, casos de uso, ventajas y limitaciones.\n"
                )
        prompt_obj = GenericPatternPrompt(lang, contexto_extra, zip_mode=zip_mode)
    else:
        prompt_obj = prompt_class(lang, contexto_extra, zip_mode=zip_mode)

    return prompt_obj.build_prompt()
