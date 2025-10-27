"""
proveedores/factory.py
Devuelve el proveedor adecuado (subclase de BaseProvider).
"""

from .openai_provider import OpenAIProvider
from .anthropic_provider import AnthropicProvider
from .gemini_provider import GeminiProvider
from .deepseek_provider import DeepSeekProvider
from .base_provider import BaseProvider

def make_provider(nombre: str, modelo: str, temperature: float = 0.2) -> BaseProvider:
    mapping = {
        "OpenAI": OpenAIProvider,
        "Anthropic": AnthropicProvider,
        "Gemini": GeminiProvider,
        "DeepSeek": DeepSeekProvider,
    }
    provider_cls = mapping.get(nombre)
    if provider_cls is None:
        raise ValueError(f"Proveedor no soportado: {nombre}")
    return provider_cls(modelo, temperature=temperature)
