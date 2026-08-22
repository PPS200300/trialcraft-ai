from __future__ import annotations


def initialize_gemini(model_name: str, api_key: str):
    if not api_key or not api_key.strip():
        raise ValueError("A Gemini API key is required only for AI-assisted drafting.")
    from langchain_google_genai import ChatGoogleGenerativeAI

    return ChatGoogleGenerativeAI(model=model_name, google_api_key=api_key, temperature=0.15)
