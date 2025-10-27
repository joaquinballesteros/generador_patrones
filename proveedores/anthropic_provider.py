from .base_provider import BaseProvider
from langchain_anthropic import ChatAnthropic
import streamlit as st
import os

class AnthropicProvider(BaseProvider):
    def __init__(self, model: str, temperature: float = 0.2):
        super().__init__(model, temperature)
        anthropic_key = st.secrets.get("ANTHROPIC_API_KEY", os.getenv("ANTHROPIC_API_KEY"))
        if not anthropic_key:
            raise ValueError("Falta ANTHROPIC_API_KEY.")
        self.llm = ChatAnthropic(
            model=model,
            api_key=anthropic_key,
            temperature=temperature
        )

    def invoke(self, prompt: str) -> str:
        return self.llm.invoke(prompt).content
