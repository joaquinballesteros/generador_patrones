from .base_provider import BaseProvider
from anthropic import Anthropic
import streamlit as st
import os

class AnthropicProvider(BaseProvider):
    def __init__(self, model: str, temperature: float = 0.2):
        super().__init__(model, temperature)
        anthropic_key = st.secrets.get("ANTHROPIC_API_KEY", os.getenv("ANTHROPIC_API_KEY"))
        if not anthropic_key:
            raise ValueError("Falta ANTHROPIC_API_KEY.")
        # Cliente de Anthropic directo (mejor control)
        self.client = Anthropic(api_key=anthropic_key)
        self.model = model
        self.temperature = temperature
        

    def invoke(self, prompt: str) -> str:
        message = self.client.messages.create(
            model=self.model,
            max_tokens=16000,
            temperature=self.temperature,
            messages=[
                {"role": "user", "content": prompt}
            ]
        )
        return message.content[0].text
