from .base_provider import BaseProvider
from langchain_openai import ChatOpenAI
import streamlit as st
import os

class OpenAIProvider(BaseProvider):
    def __init__(self, model: str, temperature: float = 0.2):
        super().__init__(model, temperature)
        openai_key = st.secrets.get("OPENAI_API_KEY", os.getenv("OPENAI_API_KEY"))
        if not openai_key:
            raise ValueError("Falta OPENAI_API_KEY.")
        self.llm = ChatOpenAI(
            model=model,
            openai_api_key=openai_key,
            temperature=temperature
        )

    def invoke(self, prompt: str) -> str:
        return self.llm.invoke(prompt).content
