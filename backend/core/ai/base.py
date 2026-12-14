from abc import ABC, abstractmethod
from .types import AIRequest, AIResponse
class AIProvider(ABC):
    name: str
    @abstractmethod
    def is_configured(self) -> bool: raise NotImplementedError
    @abstractmethod
    def generate(self, request: AIRequest) -> AIResponse: raise NotImplementedError
