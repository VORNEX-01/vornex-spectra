from django.test import SimpleTestCase, TestCase, override_settings
from django.core.cache import cache
from unittest.mock import patch
from types import SimpleNamespace
from django.core.files.uploadedfile import SimpleUploadedFile
from types import SimpleNamespace
from unittest.mock import patch
from .files import prepare_upload
from .exceptions import ProviderNotConfigured, ProviderRateLimitError, ProviderAuthenticationError
from .router import AIRouter
from .types import AIRequest, AIResponse

class FakeProvider:
    def __init__(self,response=None,error=None,configured=True): self.response,self.error,self.configured=response,error,configured
    def is_configured(self): return self.configured
    def generate(self,request):
        if self.error: raise self.error
        return self.response

class AIRouterTests(SimpleTestCase):
    def test_routes_to_default_provider(self):
        router=AIRouter({"primary":FakeProvider(AIResponse("ok","fake","test"))},"primary",[])
        self.assertEqual(router.generate(AIRequest("hello")).text,"ok")
    def test_falls_back_after_rate_limit(self):
        primary=FakeProvider(error=ProviderRateLimitError()); backup=FakeProvider(AIResponse("fallback","backup","backup-model"))
        result=AIRouter({"primary":primary,"backup":backup},"primary",["backup"]).generate(AIRequest("hello"))
        self.assertEqual(result.text,"fallback"); self.assertEqual(result.raw_metadata["fallback_attempts"],1)
    def test_missing_keys_fail_cleanly(self):
        with self.assertRaises(ProviderNotConfigured): AIRouter({"primary":FakeProvider(configured=False)},"primary",[]).generate(AIRequest("hello"))
    def test_auth_failure_does_not_fallback(self):
        primary=FakeProvider(error=ProviderAuthenticationError()); backup=FakeProvider(AIResponse("no","backup","model"))
        with self.assertRaises(ProviderAuthenticationError): AIRouter({"primary":primary,"backup":backup},"primary",["backup"]).generate(AIRequest("hello"))

class AttachmentTests(SimpleTestCase):
    def test_text_upload_is_extracted(self):
        item=prepare_upload(SimpleUploadedFile("notes.txt",b"hello",content_type="text/plain"))
        self.assertEqual(item.mime_type,"text/plain"); self.assertIn(b"hello",item.data)
    def test_unsupported_upload_is_rejected(self):
        with self.assertRaises(ValueError): prepare_upload(SimpleUploadedFile("malware.exe",b"bad"))
    def test_large_upload_is_rejected(self):
        upload=SimpleNamespace(name="big.pdf",size=13*1024*1024)
        with self.assertRaises(ValueError): prepare_upload(upload)


@override_settings(DEBUG=True)
class AIModelCatalogTests(TestCase):
    @patch("core.ai.views.AIRouter")
    def test_model_catalog_exposes_only_verified_models_and_default(self, router_cls):
        class Provider:
            model = "gemini-3.8-flash"
            def is_configured(self): return True
            def list_models(self):
                return [
                    {"id": "gemini-3.8-flash", "name": "Gemini 3.8 Flash", "group": "recommended", "provider": "gemini", "available": True, "verification_status": "smoke_tested"},
                    {"id": "gemini-3.5-flash-lite", "name": "Gemini 3.5 Flash Lite", "group": "fast", "provider": "gemini", "available": True, "verification_status": "smoke_tested"},
                ]
        router_cls.return_value._provider.return_value = Provider()
        router_cls.return_value.all_models.return_value = Provider().list_models()
        router_cls.return_value.registry = {"gemini": Provider}
        router_cls.return_value.default_provider = "gemini"
        response = self.client.get("/api/ai/models/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["default_model"], "gemini-3.8-flash")
        self.assertEqual([x["id"] for x in data["models"]], ["gemini-3.8-flash", "gemini-3.5-flash-lite"])
        self.assertEqual(data["catalog_status"], "api_key_catalogue")
        self.assertTrue(data["capabilities"]["chat"]["available"])

    @patch("core.ai.views.AIRouter")
    def test_unconfigured_provider_does_not_publish_phantom_default(self, router_cls):
        class Provider:
            model = "gemini-3.8-flash"
            def is_configured(self): return False
            def list_models(self): return []
        router_cls.return_value._provider.return_value = Provider()
        router_cls.return_value.all_models.return_value = []
        router_cls.return_value.registry = {"gemini": Provider}
        router_cls.return_value.default_provider = "gemini"
        response = self.client.get("/api/ai/models/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["models"], [])
        self.assertEqual(data["default_model"], "")
        self.assertFalse(data["capabilities"]["chat"]["available"])
        self.assertEqual(data["catalog_status"], "no_configured_models")


class GeminiVerifiedModelCatalogTests(SimpleTestCase):
    def setUp(self):
        cache.delete("spectra:disabled-model:gemini-3.8-flash")
        cache.delete("spectra:disabled-model:gemini-3.5-flash-lite")

    def tearDown(self):
        cache.delete("spectra:disabled-model:gemini-3.8-flash")
        cache.delete("spectra:disabled-model:gemini-3.5-flash-lite")

    @patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"})
    @patch("core.ai.providers.gemini.genai.Client")
    def test_only_previously_smoke_tested_allowlisted_models_are_exposed(self, client):
        client.return_value.models.list.side_effect = AssertionError("catalog endpoint must not be called")
        from core.ai.providers.gemini import GeminiProvider
        provider = GeminiProvider()
        ids = [item["id"] for item in provider.list_models()]
        self.assertEqual(ids, ["gemini-3.8-flash", "gemini-3.5-flash-lite"])
        self.assertTrue(all(item["available"] for item in provider.list_models()))
        client.return_value.models.list.assert_called()

    @patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"})
    @patch("core.ai.providers.gemini.genai.Client")
    def test_definitive_404_quarantines_only_the_unavailable_model(self, client):
        from core.ai.providers.gemini import GeminiProvider
        provider = GeminiProvider()
        provider._mark_model_unavailable("gemini-3.5-flash-lite", SimpleNamespace(status_code=404))
        ids = [item["id"] for item in provider.list_models()]
        self.assertEqual(ids, ["gemini-3.8-flash"])


class GeminiTransientRecoveryTests(SimpleTestCase):
    @patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"})
    @patch("core.ai.providers.gemini.time.sleep")
    @patch("core.ai.providers.gemini.genai.Client")
    def test_retries_a_transient_503_before_returning(self, client, sleep):
        from core.ai.providers.gemini import GeminiProvider
        class TemporaryUnavailable(Exception):
            status_code = 503
        client.return_value.models.generate_content.side_effect = [
            TemporaryUnavailable("503 UNAVAILABLE"),
            SimpleNamespace(text="recovered", usage_metadata=None),
        ]
        response = GeminiProvider().generate(AIRequest("hello", model="gemini-3.5-flash-lite"))
        self.assertEqual(response.text, "recovered")
        self.assertEqual(response.model, "gemini-3.5-flash-lite")
        self.assertEqual(client.return_value.models.generate_content.call_count, 2)
        sleep.assert_called_once_with(0.8)

    @patch.dict("os.environ", {"GEMINI_API_KEY": "test-key"})
    @patch("core.ai.providers.gemini.time.sleep")
    @patch("core.ai.providers.gemini.genai.Client")
    def test_switches_to_alternate_model_after_repeated_503(self, client, sleep):
        from core.ai.providers.gemini import GeminiProvider
        class TemporaryUnavailable(Exception):
            status_code = 503
        client.return_value.models.generate_content.side_effect = [
            TemporaryUnavailable("503 UNAVAILABLE"),
            TemporaryUnavailable("503 UNAVAILABLE"),
            SimpleNamespace(text="alternate recovered", usage_metadata=None),
        ]
        response = GeminiProvider().generate(AIRequest("hello", model="gemini-3.5-flash-lite"))
        self.assertEqual(response.text, "alternate recovered")
        self.assertEqual(response.model, "gemini-3.8-flash")
        calls = client.return_value.models.generate_content.call_args_list
        self.assertEqual([call.kwargs["model"] for call in calls], [
            "gemini-3.5-flash-lite", "gemini-3.5-flash-lite", "gemini-3.8-flash"
        ])


class OpenAIProviderTests(SimpleTestCase):
    @patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"})
    @patch("core.ai.providers.openai.OpenAIProvider._live_free_model_ids", return_value={"gpt-4o-mini"})
    @patch("core.ai.providers.openai.OpenAIProvider._request")
    def test_catalogue_uses_api_models_and_filters_paid_and_unrelated_models(self, request, free_ids):
        import json
        from io import BytesIO
        from core.ai.providers.openai import OpenAIProvider
        request.return_value.__enter__.return_value = BytesIO(json.dumps({
            "data": [
                {"id": "gpt-4o-mini"},
                {"id": "gpt-5.4"},
                {"id": "gpt-5.3"},
                {"id": "gpt-5.4-codex"},
                {"id": "text-embedding-3-large"},
                {"id": "gpt-4.1"},
            ]
        }).encode())
        models = OpenAIProvider().list_models()
        self.assertEqual([item["id"] for item in models], ["gpt-4o-mini"])
        self.assertTrue(all(item["provider"] == "openai" and item["free"] for item in models))
        self.assertEqual(models[0]["group"], "recommended")
        free_ids.assert_called_once()

    @patch.dict("os.environ", {"OPENAI_API_KEY": ""})
    def test_openai_models_are_not_exposed_without_api_key(self):
        from core.ai.providers.openai import OpenAIProvider
        self.assertEqual(OpenAIProvider().list_models(), [])
