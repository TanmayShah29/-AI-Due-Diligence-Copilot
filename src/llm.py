"""LLM provider abstraction — swap providers via LLM_PROVIDER in .env."""
from __future__ import annotations

from src.config import config


def get_llm():
    """Return a LangChain chat model configured from environment settings."""
    provider = config.llm_provider

    if provider == "openai":
        from langchain_openai import ChatOpenAI
        return ChatOpenAI(model=config.llm_model, api_key=config.llm_api_key)

    if provider == "anthropic":
        from langchain_anthropic import ChatAnthropic
        return ChatAnthropic(model=config.llm_model, api_key=config.llm_api_key)

    if provider == "google_genai":
        from langchain_google_genai import ChatGoogleGenerativeAI
        return ChatGoogleGenerativeAI(model=config.llm_model, google_api_key=config.llm_api_key)

    if provider == "ollama":
        from langchain_ollama import ChatOllama
        return ChatOllama(model=config.llm_model)

    if provider == "groq":
        from langchain_groq import ChatGroq
        return ChatGroq(model=config.llm_model, api_key=config.llm_api_key)

    raise ValueError(f"Unsupported LLM_PROVIDER: {provider}")


def generate(prompt: str) -> str:
    llm = get_llm()
    response = llm.invoke(prompt)
    return getattr(response, "content", str(response))
