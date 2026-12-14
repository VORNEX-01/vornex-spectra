import json
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.utils import timezone

from core.models import Prospect, ProspectOutcome, ProspectInteraction, StrategyMemory


class StrategyMemoryApiTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(username="strategy-owner", password="test-pass-123")
        self.other = User.objects.create_user(username="strategy-other", password="test-pass-123")
        self.client.force_login(self.owner)

    def test_create_list_update_and_delete_strategy_memory(self):
        payload = {
            "kind": "outreach", "title": "Short evidence-led opening",
            "channel": "linkedin", "audience": "B2B founders",
            "approach": "Lead with one verified website issue.",
            "lesson": "Keep the first message focused.",
            "evidence_notes": "Owner-reviewed notes from three conversations.",
            "confidence": "0.7",
        }
        created = self.client.post("/api/strategy-memory/", data=json.dumps(payload), content_type="application/json")
        self.assertEqual(created.status_code, 201)
        memory_id = created.json()["id"]
        self.assertEqual(StrategyMemory.objects.get(id=memory_id).owner, self.owner)
        listed = self.client.get("/api/strategy-memory/")
        self.assertEqual(len(listed.json()["items"]), 1)
        updated = self.client.patch(
            f"/api/strategy-memory/{memory_id}/",
            data=json.dumps({"lesson": "Ask one specific question.", "state": "retired"}),
            content_type="application/json",
        )
        self.assertEqual(updated.status_code, 200)
        self.assertEqual(updated.json()["lesson"], "Ask one specific question.")
        self.assertEqual(updated.json()["state"], "retired")
        deleted = self.client.delete(f"/api/strategy-memory/{memory_id}/")
        self.assertEqual(deleted.status_code, 200)
        self.assertFalse(StrategyMemory.objects.filter(id=memory_id).exists())

    def test_strategy_validation_and_owner_isolation(self):
        invalid = self.client.post(
            "/api/strategy-memory/",
            data=json.dumps({"kind": "unknown", "title": "Bad", "confidence": 2}),
            content_type="application/json",
        )
        self.assertEqual(invalid.status_code, 400)
        foreign = StrategyMemory.objects.create(owner=self.other, kind="outreach", title="Private")
        self.assertEqual(self.client.patch(
            f"/api/strategy-memory/{foreign.id}/",
            data=json.dumps({"title": "Changed"}), content_type="application/json",
        ).status_code, 404)
        self.assertEqual(self.client.delete(f"/api/strategy-memory/{foreign.id}/").status_code, 404)
        self.assertEqual(self.client.get("/api/strategy-memory/").json()["items"], [])

    def test_outcome_analytics_uses_latest_outcome_and_discloses_method(self):
        p1 = Prospect.objects.create(owner=self.owner, company_name="Won Co", source_url="https://directory.example/listing/1")
        p2 = Prospect.objects.create(owner=self.owner, company_name="Lost Co", source_url="https://directory.example/listing/2")
        p3 = Prospect.objects.create(owner=self.owner, company_name="No Result Co", source_url="https://referrals.example/entry")
        same_time = timezone.now()
        ProspectOutcome.objects.create(prospect=p1, result="lost", occurred_at=same_time)
        ProspectOutcome.objects.create(prospect=p1, result="won", value_amount=Decimal("1250.00"), currency="USD", occurred_at=same_time)
        ProspectOutcome.objects.create(prospect=p2, result="lost", occurred_at=timezone.now())
        ProspectInteraction.objects.create(prospect=p1, channel="linkedin", direction="outbound", occurred_at=timezone.now())
        ProspectInteraction.objects.create(prospect=p2, channel="linkedin", direction="outbound", occurred_at=timezone.now())
        ProspectInteraction.objects.create(prospect=p3, channel="email", direction="outbound", occurred_at=timezone.now())

        response = self.client.get("/api/analytics/outcomes/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertEqual(data["summary"]["total_prospects"], 3)
        self.assertEqual(data["summary"]["prospects_with_outcome"], 2)
        self.assertEqual(data["summary"]["won"], 1)
        self.assertEqual(data["summary"]["lost"], 1)
        self.assertEqual(data["summary"]["prospects_without_outcome"], 1)
        self.assertEqual(data["summary"]["won_value_by_currency"]["USD"], "1250.00")
        self.assertIn("not causal", data["methodology"])
        directory = next(x for x in data["by_source"] if x["source"] == "directory.example")
        self.assertEqual(directory["lead_count"], 2)
        self.assertEqual(directory["won"], 1)
        linkedin = next(x for x in data["by_channel"] if x["channel"] == "linkedin")
        self.assertEqual(linkedin["prospects_contacted"], 2)
        self.assertEqual(linkedin["won"], 1)

    def test_analytics_excludes_other_owner_records(self):
        Prospect.objects.create(owner=self.other, company_name="Other", source_url="https://other.example")
        Prospect.objects.create(owner=self.owner, company_name="Malformed source", source_url="https://[invalid")
        response = self.client.get("/api/analytics/outcomes/")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["summary"]["total_prospects"], 1)
        self.assertEqual(response.json()["by_source"][0]["source"], "unspecified")
