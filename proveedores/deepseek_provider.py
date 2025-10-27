from .base_provider import BaseProvider
from langchain_openai import ChatOpenAI
import streamlit as st
import os

class DeepSeekProvider(BaseProvider):
    def __init__(self, model: str, temperature: float = 0.2):
        super().__init__(model, temperature)
        deepseek_key = st.secrets.get("DEEPSEEK_API_KEY", os.getenv("DEEPSEEK_API_KEY"))
        if not deepseek_key:
            raise ValueError("Falta DEEPSEEK_API_KEY.")
        self.llm = ChatOpenAI(
            model=model,
            openai_api_key=deepseek_key,
            openai_api_base="https://api.deepseek.com/",
            temperature=temperature,
        )

    def invoke(self, prompt: str) -> str:
        return self.llm.invoke(prompt).content
