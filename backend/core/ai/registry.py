from .providers.gemini import GeminiProvider
def build_provider_registry(): return {"gemini": GeminiProvider}
