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

_MAPPING = {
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

def get_pattern_help(pattern_key: str) -> str:
    prompt_class = _MAPPING.get(pattern_key)

    if prompt_class is None:
        class GenericPatternPrompt(BasePatternPrompt):
            def pattern_header(self_inner) -> str:
                return (
                    f"\\nPatrón: {pattern_key}\\n"
                    "ATENCIÓN:\\n"
                    "- No hay plantilla específica interna para este patrón.\\n"
                    "- Describe piezas típicas, casos de uso, ventajas y limitaciones.\\n"
                )
            def pattern_input(self_inner) -> str:
                return (
                    "Describe el dominio del problema, los actores principales y "
                    "qué comportamiento quieres encapsular, extender o hacer variable con este patrón."
                )
        return GenericPatternPrompt("?", "", False).pattern_input()

    tmp = prompt_class(lang="(aún sin lenguaje)", contexto="", zip_mode=False)
    return tmp.pattern_input()

def build_prompt_for_pattern(pattern_key: str, lang: str, contexto_extra: str, zip_mode: bool=False) -> str:
    prompt_class = _MAPPING.get(pattern_key)

    if prompt_class is None:
        class GenericPatternPrompt(BasePatternPrompt):
            def pattern_header(self_inner) -> str:
                return (
                    f"\\nPatrón: {pattern_key}\\n"
                    "ATENCIÓN:\\n"
                    "- No hay plantilla específica interna para este patrón.\\n"
                    "- Describe piezas típicas, casos de uso, ventajas y limitaciones.\\n"
                )
            def pattern_input(self_inner) -> str:
                return (
                    "Describe el dominio del problema, los actores principales y "
                    "qué comportamiento quieres encapsular, extender o hacer variable con este patrón."
                )
        prompt_obj = GenericPatternPrompt(lang, contexto_extra, zip_mode=zip_mode)
    else:
        prompt_obj = prompt_class(lang, contexto_extra, zip_mode=zip_mode)

    return prompt_obj.build_prompt()
