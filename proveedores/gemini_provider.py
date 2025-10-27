from .base_provider import BaseProvider
from langchain_google_genai import ChatGoogleGenerativeAI
import streamlit as st
import os

class GeminiProvider(BaseProvider):
    def __init__(self, model: str, temperature: float = 0.2):
        super().__init__(model, temperature)
        google_key = st.secrets.get("GOOGLE_API_KEY", os.getenv("GOOGLE_API_KEY"))
        if not google_key:
            raise ValueError("Falta GOOGLE_API_KEY.")
        self.llm = ChatGoogleGenerativeAI(
            model=model,
            google_api_key=google_key,
            temperature=temperature
        )

    def invoke(self, prompt: str) -> str:
        return self.llm.invoke(prompt).content
