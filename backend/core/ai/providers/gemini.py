import os
import re
import logging
import time
from django.core.cache import cache
from google import genai
from google.genai import types
from ..base import AIProvider
from ..exceptions import ProviderAuthenticationError, ProviderRateLimitError, ProviderUnavailableError, ProviderRequestError
from ..types import AIRequest, AIResponse


logger = logging.getLogger(__name__)


class GeminiProvider(AIProvider):
    name = "gemini"

    MODEL_FALLBACKS = {"gemini-3.8-flash": "gemini-3.5-flash-lite", "gemini-3.5-flash-lite": "gemini-3.8-flash"}
    # Snapshot of models that passed a live minimal-response test with the configured API key.
    VERIFIED_MODEL_IDS = frozenset({
        "gemini-3-flash-preview",
        "gemini-3.8-flash",
        "gemini-3.7-flash",
        "gemini-3.6-flash",
        "gemini-3.5-flash",
        "gemini-flash-latest",
        "gemini-4-hydrogen",
        "gemini-3.5-flash-lite",
        "gemini-3.1-flash-lite",
        "gemini-3.1-flash-lite-preview",
        "gemini-flash-lite-latest",
    })

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.model = os.getenv("GEMINI_MODEL", "gemini-3.8-flash").strip()
        http_options = types.HttpOptions(
            timeout=int(os.getenv("GEMINI_HTTP_TIMEOUT_MS", "90000")),
            retry_options=types.HttpRetryOptions(attempts=1),
        )
        self._client = genai.Client(api_key=self.api_key, http_options=http_options) if self.api_key else None
        self.last_stream_model = self.model

    def is_configured(self):
        return bool(self.api_key)

    def list_models(self):
        if not self._client:
            return []
        try:
            candidates = []
            for item in self._client.models.list():
                model_id = str(getattr(item, "name", "") or "").removeprefix("models/")
                actions = (getattr(item, "supported_actions", None)
                           or getattr(item, "supported_generation_methods", None) or [])
                if not model_id.startswith("gemini-"):
                    continue
                if not any("generatecontent" in str(action).lower() for action in actions):
                    continue
                lowered = model_id.lower()
                excluded = ("embedding", "aqa", "robotics", "computer-use", "image",
                            "audio", "live", "tts", "transcribe", "veo", "nano-banana")
                if any(term in lowered for term in excluded):
                    continue
                if model_id in self.VERIFIED_MODEL_IDS and not cache.get("spectra:disabled-model:" + model_id):
                    candidates.append(model_id)

            def rank(model_id):
                lowered = model_id.lower()
                family = 0 if "pro" in lowered else (1 if "flash" in lowered and "lite" not in lowered else 2)
                match = re.search(r"gemini-(\d+(?:\.\d+)*)", lowered)
                version = tuple(int(x) for x in match.group(1).split(".")) if match else (0,)
                return family, tuple(-x for x in version), lowered

            candidates = sorted(set(candidates), key=rank)
            result = []
            for index, model_id in enumerate(candidates):
                lowered = model_id.lower()
                group = "recommended" if index == 0 else ("reasoning" if "pro" in lowered else ("fast" if "flash" in lowered else "general"))
                result.append({
                    "id": model_id, "name": model_id.replace("-", " ").title(),
                    "group": group, "capability": "chat",
                    "verification_status": "smoke_tested",
                    "provider": self.name, "available": True,
                })
            return result
        except Exception:
            logger.exception("Could not retrieve Gemini chat models from the live API catalogue.")
            return []

    @staticmethod
    def _mark_model_unavailable(model, exc):
        status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
        message = str(exc).lower()
        if status == 404 or "not_found" in message or "model not found" in message:
            cache.set("spectra:disabled-model:" + model, True, 24 * 60 * 60)

    def _build_contents(self, request):
        contents = [request.prompt]
        for attachment in request.attachments:
            contents.append(types.Part.from_bytes(data=attachment.data, mime_type=attachment.mime_type))
        return contents

    def _build_config(self, request):
        options = {
            "system_instruction": request.system_instruction or None,
            "temperature": 0.35,
            "max_output_tokens": int(os.getenv("AI_WEBSITE_ANALYSIS_MAX_OUTPUT_TOKENS", "2048")) if request.task == "website_opportunity_analysis" else int(os.getenv("AI_MAX_OUTPUT_TOKENS", "4096")),
        }
        if request.task == "website_opportunity_analysis":
            options["response_mime_type"] = "application/json"
        return types.GenerateContentConfig(**options)

    @staticmethod
    def _translate_error(exc, streaming=False):
        raw_message = str(exc)
        status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
        safe_message = re.sub(
            r"(?i)(AIza[0-9A-Za-z_-]{20,}|Bearer\s+\S+|(?:api[_ -]?key|key|token)[=: ]+\S+)",
            "[REDACTED]",
            raw_message,
        )
        logger.warning(
            "Gemini provider request failed: exception_type=%s status=%s message=%s",
            type(exc).__name__, status, safe_message[:500],
        )
        message = raw_message.lower()
        status = getattr(exc, "status_code", None) or getattr(exc, "code", None)
        if status == 403 and ("<!doctype html" in message or "<html" in message):
            raise ProviderRequestError(
                "Gemini API returned an HTML 403 response. The upstream network/access layer blocked the request; this does not confirm that the API key is invalid."
            ) from exc
        if status in (401, 403) or "api key" in message or "permission" in message:
            raise ProviderAuthenticationError("Gemini authentication failed.") from exc
        if status == 429 or "rate" in message or "quota" in message or "resource_exhausted" in message:
            raise ProviderRateLimitError("Gemini quota or rate limit reached. Try again shortly or choose another model.") from exc
        if status == 404 or "not_found" in message:
            raise ProviderRequestError("This Gemini model is no longer available to this API key. Choose another model from the list.") from exc
        error_type = type(exc).__name__.lower()
        if (
            (status and str(status).isdigit() and int(status) >= 500)
            or "unavailable" in message
            or "timeout" in message
            or "timed out" in message
            or "readtimeout" in error_type
            or "connecttimeout" in error_type
            or "networkerror" in error_type
        ):
            raise ProviderUnavailableError("Gemini is temporarily unavailable.") from exc
        raise ProviderRequestError("Gemini rejected the streaming request." if streaming else "Gemini rejected the request.") from exc

    def generate_stream(self, request: AIRequest):
        if not self._client:
            from ..exceptions import ProviderNotConfigured
            raise ProviderNotConfigured("Gemini API key is not configured.")
        model = request.model or self.model
        self.last_stream_model = model

        def open_stream(candidate):
            return iter(self._client.models.generate_content_stream(
                model=candidate, contents=self._build_contents(request), config=self._build_config(request)
            ))

        try:
            iterator = open_stream(model)
            try:
                first = next(iterator)
            except StopIteration:
                return
            except Exception as exc:
                self._mark_model_unavailable(model, exc)
                try:
                    self._translate_error(exc, streaming=True)
                except ProviderUnavailableError:
                    fallback = self.MODEL_FALLBACKS.get(model)
                    if not fallback:
                        raise
                    iterator = open_stream(fallback)
                    try:
                        first = next(iterator)
                    except Exception as fallback_exc:
                        self._mark_model_unavailable(fallback, fallback_exc)
                        self._translate_error(fallback_exc, streaming=True)
                    model = fallback
                    self.last_stream_model = fallback
            text = getattr(first, "text", "") or ""
            if text:
                yield text
            for chunk in iterator:
                text = getattr(chunk, "text", "") or ""
                if text:
                    yield text
        except Exception as exc:
            self._mark_model_unavailable(model, exc)
            self._translate_error(exc, streaming=True)

    def _generate_with_recovery(self, model, contents, config):
        from ..exceptions import ProviderRateLimitError
        candidates = [candidate for candidate in dict.fromkeys([model, self.MODEL_FALLBACKS.get(model)]) if candidate]
        last_error = None
        for candidate in candidates:
            for attempt in range(2):
                try:
                    result = self._client.models.generate_content(model=candidate, contents=contents, config=config)
                    if candidate != model:
                        logger.info("Gemini recovered request with alternate model %s", candidate)
                    return result, candidate
                except Exception as exc:
                    self._mark_model_unavailable(candidate, exc)
                    try:
                        self._translate_error(exc)
                    except (ProviderUnavailableError, ProviderRateLimitError) as translated:
                        last_error = translated
                        if attempt == 0:
                            time.sleep(0.8)
                            continue
                        logger.warning("Gemini model %s exhausted transient retries; trying alternate model.", candidate)
                        break
        if last_error:
            raise last_error
        raise ProviderUnavailableError("Gemini could not complete the request with an available model.")

    def generate(self, request: AIRequest) -> AIResponse:
        if not self._client:
            from ..exceptions import ProviderNotConfigured
            raise ProviderNotConfigured("Gemini API key is not configured.")
        model = request.model or self.model
        result, model = self._generate_with_recovery(model, self._build_contents(request), self._build_config(request))
        usage = getattr(result, "usage_metadata", None)
        return AIResponse(
            text=getattr(result, "text", "") or "",
            provider=self.name,
            model=model,
            input_tokens=int(getattr(usage, "prompt_token_count", 0) or 0),
            output_tokens=int(getattr(usage, "candidates_token_count", 0) or 0),
            total_tokens=int(getattr(usage, "total_token_count", 0) or 0),
        )
