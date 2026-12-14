class AIError(Exception): pass
class ProviderNotConfigured(AIError): pass
class ProviderAuthenticationError(AIError): pass
class ProviderRateLimitError(AIError): pass
class ProviderUnavailableError(AIError): pass
class ProviderRequestError(AIError): pass
