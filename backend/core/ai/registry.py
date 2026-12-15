from .providers.gemini import GeminiProvider
from .providers.openai import OpenAIProvider


def build_provider_registry():
    return {"gemini": GeminiProvider, "openai": OpenAIProvider}
