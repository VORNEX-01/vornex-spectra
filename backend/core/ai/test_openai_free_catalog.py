from django.test import SimpleTestCase
from unittest.mock import patch
from core.ai.providers.openai import OpenAIProvider


class OpenAIFreePricingFilterTests(SimpleTestCase):
    def test_only_zero_input_and_output_prices_are_free(self):
        pricing = """
| Model | Input | Output | Cached input |
| --- | --- | --- | --- |
| gpt-free-alpha | $0.00 | $0.00 | $0.00 |
| gpt-paid-beta | $0.10 | $0.50 | $0.01 |
| gpt-free-gamma | $0 | $0.00 | $0 |
"""
        self.assertEqual(
            OpenAIProvider._free_model_ids_from_pricing(pricing),
            {"gpt-free-alpha", "gpt-free-gamma"},
        )

    @patch.dict("os.environ", {"OPENAI_API_KEY": "test-key"})
    @patch("core.ai.providers.openai.OpenAIProvider._live_free_model_ids", side_effect=RuntimeError("pricing unavailable"))
    @patch("core.ai.providers.openai.OpenAIProvider._request")
    def test_pricing_source_failure_hides_all_models(self, request, pricing):
        from io import BytesIO
        import json
        request.return_value.__enter__.return_value = BytesIO(json.dumps({
            "data": [{"id": "gpt-6-luna"}]
        }).encode())
        self.assertEqual(OpenAIProvider().list_models(), [])
