from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from django.utils import timezone

from core.models import Prospect, ProspectEvidence, ProspectFinding, ProspectInteraction
from core.scoring import calculate_opportunity_score


@override_settings(DEBUG=True)
class OpportunityScoringTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(username="score-owner", password="test-pass-123")
        self.other = User.objects.create_user(username="score-other", password="test-pass-123")
        self.prospect = Prospect.objects.create(
            owner=self.owner, company_name="Scoring Prospect",
            contact_name="Jane", contact_role="Founder",
            linkedin_url="https://www.linkedin.com/in/jane/",
        )

    def test_empty_prospect_has_no_score(self):
        result = calculate_opportunity_score(self.prospect)
        self.assertIsNone(result["score"])
        self.assertEqual(result["status"], "insufficient_data")

    def test_score_uses_only_evidence_linked_findings_and_caps_component(self):
        evidence = ProspectEvidence.objects.create(
            prospect=self.prospect, title="Audit capture", verified=True,
            observed_at=timezone.now(), confidence="0.95",
        )
        ProspectFinding.objects.create(
            prospect=self.prospect, evidence=evidence, category="seo",
            severity="high", state="verified", title="Missing metadata",
            confidence="1.0",
        )
        ProspectFinding.objects.create(
            prospect=self.prospect, category="security",
            severity="critical", state="verified", title="No source evidence",
            confidence="1.0",
        )
        result = calculate_opportunity_score(self.prospect)
        self.assertEqual(result["components"]["website_opportunity"]["score"], 8.0)
        self.assertEqual(result["components"]["website_opportunity"]["eligible_findings"], 1)
        self.assertEqual(result["components"]["contactability"]["score"], 25)
        self.assertEqual(result["components"]["evidence_quality"]["score"], 11)

    def test_disputed_and_hypothesis_findings_are_discounted(self):
        evidence = ProspectEvidence.objects.create(
            prospect=self.prospect, title="Evidence", verified=False,
            observed_at=timezone.now(),
        )
        ProspectFinding.objects.create(
            prospect=self.prospect, evidence=evidence, category="seo",
            severity="critical", state="disputed", title="Disputed",
            confidence="1.0",
        )
        ProspectFinding.objects.create(
            prospect=self.prospect, evidence=evidence, category="seo",
            severity="high", state="hypothesis", title="Hypothesis",
            confidence="0.5",
        )
        result = calculate_opportunity_score(self.prospect)
        self.assertEqual(result["components"]["website_opportunity"]["score"], 1.0)

    def test_unverified_recent_evidence_does_not_add_freshness_points(self):
        ProspectEvidence.objects.create(
            prospect=self.prospect, title="Unverified recent import",
            verified=False, observed_at=timezone.now(),
        )
        result = calculate_opportunity_score(self.prospect)
        self.assertEqual(result["components"]["evidence_quality"]["score"], 0)
        self.assertIsNone(result["components"]["evidence_quality"]["latest_evidence_at"])

    def test_engagement_counts_recorded_interactions_and_pipeline_stage(self):
        now = timezone.now()
        ProspectInteraction.objects.create(
            prospect=self.prospect, channel="linkedin", direction="inbound",
            occurred_at=now,
        )
        ProspectInteraction.objects.create(
            prospect=self.prospect, channel="linkedin", direction="outbound",
            occurred_at=now,
        )
        self.prospect.status = Prospect.Status.PROPOSAL
        self.prospect.save()
        ProspectEvidence.objects.create(
            prospect=self.prospect, title="Imported source", verified=False,
        )
        result = calculate_opportunity_score(self.prospect, now=now)
        self.assertEqual(result["components"]["engagement"]["score"], 14)
        self.assertIsNotNone(result["score"])

    def test_endpoint_persists_score_and_is_owner_scoped(self):
        self.client.force_login(self.owner)
        ProspectEvidence.objects.create(
            prospect=self.prospect, title="Source", verified=True,
            observed_at=timezone.now(),
        )
        response = self.client.post(f"/api/prospects/{self.prospect.id}/score/")
        self.assertEqual(response.status_code, 200, response.content)
        self.prospect.refresh_from_db()
        self.assertEqual(self.prospect.opportunity_score, response.json()["score"])
        other = Prospect.objects.create(owner=self.other, company_name="Private")
        denied = self.client.post(f"/api/prospects/{other.id}/score/")
        self.assertEqual(denied.status_code, 404)

    def test_endpoint_returns_422_without_evidence_or_activity(self):
        self.client.force_login(self.owner)
        response = self.client.post(f"/api/prospects/{self.prospect.id}/score/")
        self.assertEqual(response.status_code, 422)
        self.assertIsNone(response.json()["score"])


    def test_score_endpoint_keeps_csrf_enforced_in_production(self):
        from django.test import Client
        with override_settings(DEBUG=False):
            client = Client(enforce_csrf_checks=True)
            response = client.post(f"/api/prospects/{self.prospect.id}/score/")
            self.assertEqual(response.status_code, 403)
