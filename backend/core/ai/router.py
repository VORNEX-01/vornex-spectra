import os, logging
from .exceptions import AIError, ProviderNotConfigured, ProviderAuthenticationError, ProviderRateLimitError, ProviderUnavailableError
from .registry import build_provider_registry
logger=logging.getLogger(__name__)
class AIRouter:
    RETRYABLE=(ProviderRateLimitError,ProviderUnavailableError)
    def __init__(self,providers=None,default_provider=None,fallbacks=None):
        self.registry=providers if providers is not None else build_provider_registry(); self.default_provider=default_provider or os.getenv("AI_DEFAULT_PROVIDER","gemini"); configured=os.getenv("AI_FALLBACK_PROVIDERS",""); self.fallbacks=fallbacks if fallbacks is not None else [x.strip() for x in configured.split(",") if x.strip()]
    def _provider(self,name):
        factory=self.registry.get(name); return (factory() if callable(factory) else factory) if factory is not None else None
    def generate(self,request):
        failures=[]
        for name in list(dict.fromkeys([self.default_provider,*self.fallbacks])):
            provider=self._provider(name)
            if provider is None or not provider.is_configured(): failures.append((name,"not_configured")); continue
            try:
                response=provider.generate(request); response.raw_metadata["fallback_attempts"]=len(failures); return response
            except self.RETRYABLE as exc: logger.warning("AI provider %s failed transiently: %s",name,type(exc).__name__); failures.append((name,type(exc).__name__))
            except (ProviderAuthenticationError,ProviderNotConfigured): raise
            except AIError: raise
        if failures and all(reason=="not_configured" for _,reason in failures): raise ProviderNotConfigured("No AI provider has an API key configured.")
        raise AIError("All configured AI providers failed: "+", ".join(f"{n} ({e})" for n,e in failures))
    def status(self):
        return {"default_provider":self.default_provider,"fallback_providers":self.fallbacks,"providers":{name:{"configured":bool((p:=self._provider(name)) and p.is_configured())} for name in self.registry}}
