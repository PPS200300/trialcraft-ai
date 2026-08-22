from __future__ import annotations


def initialize_model(provider: str, model_name: str, api_key: str):
    """Create the selected provider client without persisting a user key."""
    if not api_key or not api_key.strip():
        raise ValueError("An AI provider API key is required for AI-assisted drafting.")
    if provider == "Google AI":
        from langchain_google_genai import ChatGoogleGenerativeAI

        return ChatGoogleGenerativeAI(model=model_name, google_api_key=api_key, temperature=0.2)
    if provider == "OpenAI":
        from langchain_openai import ChatOpenAI

        return ChatOpenAI(model=model_name, api_key=api_key, temperature=0.2)
    if provider == "Anthropic":
        from langchain_anthropic import ChatAnthropic

        return ChatAnthropic(model=model_name, api_key=api_key, temperature=0.2)
    raise ValueError(f"Unsupported AI provider: {provider}")
