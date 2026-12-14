import json
from unittest.mock import patch
from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings
from core.models import Prospect, ProspectEvidence, ProspectInsight, OutreachDraft
from core.ai.types import AIResponse


@override_settings(DEBUG=True)
class ProspectWorkflowAPITests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(username="owner", password="test-pass-123")
        self.other = User.objects.create_user(username="other", password="test-pass-123")
        self.prospect = Prospect.objects.create(owner=self.owner, company_name="Northstar Studio", website="https://northstar.example")
        self.other_prospect = Prospect.objects.create(owner=self.other, company_name="Other Company")

    def test_prospect_list_is_scoped_to_authenticated_owner(self):
        self.client.force_login(self.owner)
        response = self.client.get("/api/prospects/")
        self.assertEqual(response.status_code, 200)
        names = [item["company_name"] for item in response.json()["items"]]
        self.assertEqual(names, ["Northstar Studio"])

    def test_create_prospect_and_reject_invalid_score(self):
        self.client.force_login(self.owner)
        response = self.client.post("/api/prospects/", data=json.dumps({
            "company_name": "New Prospect", "website": "https://new.example", "opportunity_score": 101,
        }), content_type="application/json")
        self.assertEqual(response.status_code, 400)
        self.assertFalse(Prospect.objects.filter(company_name="New Prospect").exists())

    def test_evidence_and_finding_must_belong_to_same_prospect(self):
        self.client.force_login(self.owner)
        evidence_response = self.client.post(f"/api/prospects/{self.prospect.id}/evidence/", data=json.dumps({
            "kind": "website", "source_url": "https://northstar.example/pricing",
            "title": "Pricing page observation", "content": "Pricing page is publicly accessible.",
            "verified": True, "confidence": 0.95,
        }), content_type="application/json")
        self.assertEqual(evidence_response.status_code, 201, evidence_response.json())
        evidence_id = evidence_response.json()["id"]
        finding_response = self.client.post(f"/api/prospects/{self.other_prospect.id}/findings/", data=json.dumps({
            "category": "website", "title": "Cross-client finding", "evidence_id": evidence_id,
        }), content_type="application/json")
        self.assertEqual(finding_response.status_code, 404)
        self.assertEqual(self.other_prospect.findings.count(), 0)

    def test_invalid_confidence_and_outcome_values_return_400(self):
        self.client.force_login(self.owner)
        bad_evidence = self.client.post(
            f"/api/prospects/{self.prospect.id}/evidence/",
            data=json.dumps({"title": "Bad confidence", "confidence": "not-a-number"}),
            content_type="application/json",
        )
        self.assertEqual(bad_evidence.status_code, 400)
        bad_outcome = self.client.post(
            f"/api/prospects/{self.prospect.id}/outcomes/",
            data=json.dumps({"result": "won", "value_amount": "-25"}),
            content_type="application/json",
        )
        self.assertEqual(bad_outcome.status_code, 400)
        self.assertEqual(self.prospect.outcomes.count(), 0)

    def test_outreach_is_saved_as_draft_not_sent(self):
        self.client.force_login(self.owner)
        response = self.client.post(f"/api/prospects/{self.prospect.id}/outreach/", data=json.dumps({
            "channel": "linkedin", "language": "en", "body": "A tailored first-contact draft.",
        }), content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self.assertEqual(response.json()["status"], OutreachDraft.Status.DRAFT)
        self.assertEqual(self.prospect.outreach_drafts.count(), 1)

    def test_detail_includes_interaction_and_outcome_history(self):
        from core.models import ProspectInteraction, ProspectOutcome
        from django.utils import timezone
        ProspectInteraction.objects.create(
            prospect=self.prospect, channel="linkedin", direction="outbound",
            content="Sent an owner-approved message.", occurred_at=timezone.now(),
        )
        ProspectOutcome.objects.create(
            prospect=self.prospect, result="no_response", notes="Waiting for reply.",
        )
        self.client.force_login(self.owner)
        response = self.client.get(f"/api/prospects/{self.prospect.id}/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertEqual(len(payload["interactions"]), 1)
        self.assertEqual(payload["interactions"][0]["direction"], "outbound")
        self.assertEqual(len(payload["outcomes"]), 1)
        self.assertEqual(payload["outcomes"][0]["result"], "no_response")

    def test_outcome_updates_pipeline_status(self):
        self.client.force_login(self.owner)
        response = self.client.post(f"/api/prospects/{self.prospect.id}/outcomes/", data=json.dumps({
            "result": "won", "value_amount": "1200", "currency": "USD",
        }), content_type="application/json")
        self.assertEqual(response.status_code, 201)
        self.prospect.refresh_from_db()
        self.assertEqual(self.prospect.status, Prospect.Status.WON)


    def test_prospect_mutations_keep_csrf_enforced_outside_debug(self):
        from django.test import Client
        with override_settings(DEBUG=False):
            client = Client(enforce_csrf_checks=True)
            response = client.post(
                "/api/prospects/",
                data=json.dumps({"company_name": "CSRF check"}),
                content_type="application/json",
            )
            self.assertEqual(response.status_code, 403)


@override_settings(DEBUG=True)
class ProspectCSVImportTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(username="csv-owner", password="test-pass-123")
        self.other = User.objects.create_user(username="csv-other", password="test-pass-123")
        self.existing = Prospect.objects.create(
            owner=self.owner, company_name="Existing Co", website="https://www.existing.example/about",
            domain="existing.example",
        )
        self.other_existing = Prospect.objects.create(
            owner=self.other, company_name="Private Co", website="https://private.example",
        )
        self.client.force_login(self.owner)

    def test_preview_identifies_ready_duplicates_and_invalid_rows_without_writing(self):
        content = (
            "company_name,website,contact_name,source_url\n"
            "New Co,https://new.example,Jane,https://directory.example/new\n"
            "Duplicate Co,https://existing.example,Alex,https://directory.example/existing\n"
            "Missing Name,https://missing.example,,\n"
            ",https://blank.example,,\n"
        )
        response = self.client.post("/api/prospects/import/preview/", data=content, content_type="text/csv")
        self.assertEqual(response.status_code, 200, response.content)
        payload = response.json()
        self.assertEqual(payload["total"], 4)
        self.assertEqual(payload["ready"], 2)
        self.assertEqual(payload["duplicates"], 1)
        self.assertEqual(payload["invalid"], 1)
        self.assertEqual(Prospect.objects.filter(owner=self.owner).count(), 1)
        self.assertEqual(ProspectEvidence.objects.count(), 0)

    def test_commit_creates_prospects_and_unverified_import_evidence(self):
        content = (
            "company_name,website,contact_name,source_url\n"
            "New Co,https://new.example,Jane,https://directory.example/new\n"
        )
        response = self.client.post("/api/prospects/import/commit/", data=content, content_type="text/csv")
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(response.json()["created_count"], 1)
        item = Prospect.objects.get(owner=self.owner, company_name="New Co")
        self.assertEqual(item.domain, "new.example")
        evidence = item.evidence.get()
        self.assertFalse(evidence.verified)
        self.assertEqual(evidence.metadata["source"], "manual_csv_import")
        self.assertEqual(evidence.metadata["source_type"], "other")
        self.assertIn("imported_at", evidence.metadata)
        self.assertEqual(evidence.source_url, "https://directory.example/new")
        self.assertIn("not been independently verified", evidence.content)

    def test_commit_skips_existing_and_same_file_duplicates(self):
        content = (
            "company_name,website\n"
            "Existing duplicate,https://existing.example/\n"
            "First new,https://new.example/\n"
            "Second same domain,https://www.new.example/other\n"
        )
        response = self.client.post("/api/prospects/import/commit/", data=content, content_type="text/csv")
        self.assertEqual(response.status_code, 201, response.content)
        payload = response.json()
        self.assertEqual(payload["created_count"], 1)
        self.assertEqual(payload["skipped_count"], 2)
        self.assertEqual(Prospect.objects.filter(owner=self.owner, domain="new.example").count(), 1)

    def test_duplicate_detection_uses_normalized_linkedin_profile_urls(self):
        self.existing.linkedin_url = "https://www.linkedin.com/in/existing-profile/"
        self.existing.save(update_fields=["linkedin_url"])
        content = (
            "company_name,website,linkedin_url\n"
            "Different domain,https://different.example,https://linkedin.com/in/EXISTING-PROFILE/?trk=public\n"
        )
        response = self.client.post(
            "/api/prospects/import/preview/", data=content, content_type="text/csv"
        )
        self.assertEqual(response.status_code, 200)
        row = response.json()["rows"][0]
        self.assertEqual(row["state"], "duplicate")
        self.assertEqual(row["duplicate_type"], "linkedin")
        self.assertEqual(row["duplicate"]["company_name"], "Existing Co")

    def test_preview_reports_ignored_columns_instead_of_silently_discarding_them(self):
        content = "Company Name,Website,Employee Count\nNorthstar,https://northstar.example,25\n"
        response = self.client.post(
            "/api/prospects/import/preview/", data=content, content_type="text/csv"
        )
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["ready"], 1)
        self.assertEqual(response.json()["ignored_columns"], ["Employee Count"])

    def test_preview_does_not_match_another_owners_records(self):
        content = "company_name,website\nPotentially private,https://private.example\n"
        response = self.client.post("/api/prospects/import/preview/", data=content, content_type="text/csv")
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["ready"], 1)

    def test_rejects_missing_required_header_and_oversized_csv(self):
        missing = self.client.post(
            "/api/prospects/import/preview/", data="website\nhttps://example.com\n", content_type="text/csv"
        )
        self.assertEqual(missing.status_code, 400)
        large = self.client.post(
            "/api/prospects/import/preview/", data=b"x" * (1024 * 1024 + 1), content_type="text/csv"
        )
        self.assertEqual(large.status_code, 413)

    def test_rejects_invalid_utf8_and_more_than_500_rows(self):
        bad_encoding = self.client.post(
            "/api/prospects/import/preview/", data=b"\xff\xfe", content_type="text/csv"
        )
        self.assertEqual(bad_encoding.status_code, 400)
        rows = "company_name\n" + "".join(f"Company {i}\n" for i in range(501))
        too_many = self.client.post(
            "/api/prospects/import/preview/", data=rows, content_type="text/csv"
        )
        self.assertEqual(too_many.status_code, 413)

    def test_manual_evidence_records_observation_time_and_capture_provenance(self):
        from datetime import datetime, timezone as dt_timezone
        content = json.dumps({
            "title": "Public pricing page observation",
            "source_url": "https://northstar.example/pricing",
            "kind": "website",
            "content": "Pricing page reviewed manually.",
            "verified": False,
        })
        response = self.client.post(
            f"/api/prospects/{self.existing.id}/evidence/",
            data=content,
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        evidence = self.existing.evidence.get()
        self.assertIsNotNone(evidence.observed_at)
        self.assertEqual(evidence.metadata["capture_method"], "owner_manual_entry")
        self.assertEqual(evidence.metadata["verification_status"], "unverified")

    def test_source_policy_registry_exposes_manual_only_boundaries(self):
        response = self.client.get("/api/prospects/source-policy/")
        self.assertEqual(response.status_code, 200)
        payload = response.json()
        self.assertTrue(payload["global_rules"]["owner_review_required"])
        self.assertEqual(payload["global_rules"]["automated_third_party_crawling"], "disabled")
        self.assertEqual(payload["global_rules"]["linkedin_scraping"], "prohibited")
        types = {item["value"]: item for item in payload["source_types"]}
        self.assertIn("company_website", types)
        self.assertEqual(types["public_professional_profile"]["automation"], "manual_review_only")
        self.assertTrue(all(item["review_required"] for item in types.values()))

    def test_manual_evidence_persists_allowlisted_source_type_and_server_owned_provenance(self):
        content = json.dumps({
            "title": "Official company services page",
            "source_url": "https://northstar.example/services",
            "kind": "website",
            "content": "Services page reviewed manually.",
            "source_type": "company_website",
            "verified": False,
            "metadata": {
                "capture_method": "forged_automated_scrape",
                "verification_status": "verified",
                "source_type": "public_regulatory_record",
            },
        })
        response = self.client.post(
            f"/api/prospects/{self.existing.id}/evidence/",
            data=content,
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        evidence = self.existing.evidence.get()
        self.assertEqual(evidence.metadata["source_type"], "company_website")
        self.assertEqual(evidence.metadata["capture_method"], "owner_manual_entry")
        self.assertEqual(evidence.metadata["verification_status"], "unverified")
        detail = self.client.get(f"/api/prospects/{self.existing.id}/")
        self.assertEqual(detail.status_code, 200)
        self.assertEqual(detail.json()["evidence"][0]["source_type"], "company_website")
        self.assertEqual(detail.json()["evidence"][0]["capture_method"], "owner_manual_entry")

    def test_manual_evidence_rejects_unknown_source_type(self):
        response = self.client.post(
            f"/api/prospects/{self.existing.id}/evidence/",
            data=json.dumps({"title": "Unknown source", "source_type": "linkedin_scrape"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.existing.evidence.exists())

    def test_source_policy_requires_authentication_outside_debug(self):
        from django.test import Client
        with override_settings(DEBUG=False):
            response = Client().get("/api/prospects/source-policy/")
            self.assertEqual(response.status_code, 401)

    def test_manual_evidence_rejects_invalid_observation_timestamp(self):
        response = self.client.post(
            f"/api/prospects/{self.existing.id}/evidence/",
            data=json.dumps({"title": "Invalid time", "observed_at": "not-a-date"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.existing.evidence.exists())

    def test_import_requires_authentication_outside_debug(self):
        from django.test import Client
        with override_settings(DEBUG=False):
            client = Client()
            response = client.post(
                "/api/prospects/import/preview/",
                data="company_name\nTest Co\n",
                content_type="text/csv",
            )
            self.assertEqual(response.status_code, 401)

    def test_import_routes_keep_csrf_enforced_outside_debug(self):
        from django.test import Client
        with override_settings(DEBUG=False):
            client = Client(enforce_csrf_checks=True)
            response = client.post(
                "/api/prospects/import/commit/",
                data="company_name\nTest Co\n",
                content_type="text/csv",
            )
            self.assertEqual(response.status_code, 403)


@override_settings(DEBUG=True)
class ProspectCompanyIntelligenceTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(username="insight-owner", password="test-pass-123")
        self.other = User.objects.create_user(username="insight-other", password="test-pass-123")
        self.prospect = Prospect.objects.create(owner=self.owner, company_name="Northstar Studio")
        self.other_prospect = Prospect.objects.create(owner=self.other, company_name="Private Studio")
        self.evidence = ProspectEvidence.objects.create(
            prospect=self.prospect,
            kind=ProspectEvidence.Kind.WEBSITE,
            source_url="https://northstar.example/services",
            title="Official services page",
            content="The page lists ecommerce and custom web development.",
            verified=False,
            metadata={"source_type": "company_website", "capture_method": "owner_manual_entry"},
        )
        self.client.force_login(self.owner)

    def test_create_insight_requires_same_prospect_evidence_and_serializes_provenance(self):
        response = self.client.post(
            f"/api/prospects/{self.prospect.id}/insights/",
            data=json.dumps({
                "title": "Offers ecommerce development",
                "category": "products_services",
                "content": "The official services page lists ecommerce development.",
                "evidence_id": str(self.evidence.id),
                "state": "observed",
                "confidence": "0.850",
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        detail = self.client.get(f"/api/prospects/{self.prospect.id}/")
        self.assertEqual(detail.status_code, 200)
        insight = detail.json()["insights"][0]
        self.assertEqual(insight["title"], "Offers ecommerce development")
        self.assertEqual(insight["evidence_id"], str(self.evidence.id))
        self.assertEqual(insight["source_type"], "company_website")
        self.assertEqual(insight["source_url"], self.evidence.source_url)
        self.assertEqual(insight["state"], "observed")

    def test_verified_insight_requires_verified_evidence(self):
        response = self.client.post(
            f"/api/prospects/{self.prospect.id}/insights/",
            data=json.dumps({
                "title": "Verified service",
                "category": "products_services",
                "evidence_id": str(self.evidence.id),
                "state": "verified",
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.prospect.insights.exists())

    def test_verified_insight_is_allowed_after_owner_verifies_evidence(self):
        self.evidence.verified = True
        self.evidence.save(update_fields=["verified"])
        response = self.client.post(
            f"/api/prospects/{self.prospect.id}/insights/",
            data=json.dumps({
                "title": "Verified service",
                "category": "products_services",
                "evidence_id": str(self.evidence.id),
                "state": "verified",
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 201, response.content)
        self.assertEqual(self.prospect.insights.get().state, "verified")

    def test_insight_rejects_evidence_from_another_prospect(self):
        other_evidence = ProspectEvidence.objects.create(
            prospect=self.other_prospect, title="Private source", source_url="https://private.example"
        )
        response = self.client.post(
            f"/api/prospects/{self.prospect.id}/insights/",
            data=json.dumps({
                "title": "Cross-prospect claim",
                "category": "industry",
                "evidence_id": str(other_evidence.id),
            }),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 400)
        self.assertFalse(self.prospect.insights.exists())

    def test_insight_rejects_unknown_category_and_invalid_confidence(self):
        base = {
            "title": "Invalid claim",
            "evidence_id": str(self.evidence.id),
            "state": "observed",
        }
        invalid_category = self.client.post(
            f"/api/prospects/{self.prospect.id}/insights/",
            data=json.dumps({**base, "category": "made_up"}),
            content_type="application/json",
        )
        self.assertEqual(invalid_category.status_code, 400)
        invalid_confidence = self.client.post(
            f"/api/prospects/{self.prospect.id}/insights/",
            data=json.dumps({**base, "category": "industry", "confidence": 2}),
            content_type="application/json",
        )
        self.assertEqual(invalid_confidence.status_code, 400)
        self.assertFalse(self.prospect.insights.exists())

    def test_insights_are_owner_scoped_and_production_auth_is_required(self):
        response = self.client.get(f"/api/prospects/{self.other_prospect.id}/insights/")
        self.assertEqual(response.status_code, 404)
        from django.test import Client
        with override_settings(DEBUG=False):
            response = Client().get(f"/api/prospects/{self.prospect.id}/insights/")
            self.assertEqual(response.status_code, 401)

    def test_deleting_evidence_also_deletes_dependent_company_insights(self):
        insight = ProspectInsight.objects.create(
            prospect=self.prospect,
            evidence=self.evidence,
            category=ProspectInsight.Category.INDUSTRY,
            title="Operates in digital services",
        )
        self.evidence.delete()
        self.assertFalse(ProspectInsight.objects.filter(id=insight.id).exists())


@override_settings(DEBUG=True)
class ProspectAIInsightSuggestionTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(username="ai-insight-owner", password="test-pass-123")
        self.other = User.objects.create_user(username="ai-insight-other", password="test-pass-123")
        self.prospect = Prospect.objects.create(owner=self.owner, company_name="Northstar Studio")
        self.other_prospect = Prospect.objects.create(owner=self.other, company_name="Private Studio")
        self.evidence = ProspectEvidence.objects.create(
            prospect=self.prospect,
            title="Official services page notes",
            source_url="https://northstar.example/services",
            content="We provide custom ecommerce development and ongoing website support for independent retailers.",
            verified=False,
            metadata={"source_type": "company_website"},
        )
        self.client.force_login(self.owner)

    def test_suggestions_require_exact_quote_and_valid_evidence_id_and_are_not_persisted(self):
        valid_quote = "custom ecommerce development"
        payload = {
            "suggestions": [
                {
                    "title": "Offers ecommerce development",
                    "category": "products_services",
                    "content": "The company lists custom ecommerce development.",
                    "evidence_id": str(self.evidence.id),
                    "supporting_quote": valid_quote,
                    "confidence": 0.82,
                },
                {
                    "title": "Has 500 employees",
                    "category": "company_size",
                    "content": "Unsupported headcount claim.",
                    "evidence_id": str(self.evidence.id),
                    "supporting_quote": "The company has five hundred employees",
                    "confidence": 0.99,
                },
                {
                    "title": "Invented source",
                    "category": "industry",
                    "content": "Claim with an unknown evidence ID.",
                    "evidence_id": "00000000-0000-0000-0000-000000000000",
                    "supporting_quote": valid_quote,
                    "confidence": 0.7,
                },
            ]
        }
        with patch(
            "core.prospect_views.generate_text",
            return_value=AIResponse(
                text=json.dumps(payload),
                provider="gemini",
                model="gemini-3.8-flash",
                input_tokens=130,
                output_tokens=75,
                total_tokens=205,
            ),
        ) as generate:
            response = self.client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(self.evidence.id)]}),
                content_type="application/json",
            )
        self.assertEqual(response.status_code, 200, response.content)
        result = response.json()
        self.assertFalse(result["persisted"])
        self.assertEqual(result["provider"], "gemini")
        self.assertEqual(result["model"], "gemini-3.8-flash")
        self.assertEqual(result["suggestion_count"], 1)
        self.assertEqual(result["rejected_unsupported"], 2)
        self.assertEqual(result["suggestions"][0]["supporting_quote"], valid_quote)
        self.assertEqual(result["suggestions"][0]["state"], "hypothesis")
        self.assertEqual(result["input_tokens"], 130)
        self.assertEqual(result["output_tokens"], 75)
        self.assertEqual(result["total_tokens"], 205)
        self.assertEqual(result["candidate_count"], 3)
        self.assertEqual(result["grounded_count"], 1)
        self.assertEqual(result["rejected_unsupported"], 2)
        self.assertEqual(result["quote_grounded_count"], 1)
        self.assertAlmostEqual(result["quote_grounding_rate"], 1 / 3, places=3)
        self.assertGreaterEqual(result["duration_ms"], 0)
        self.assertEqual(len(result["run_id"]), 36)
        suggestion = result["suggestions"][0]
        self.assertEqual(len(suggestion["fingerprint"]), 64)
        self.assertEqual(suggestion["review_status"], "pending")
        from core.models import ProspectInsightSuggestionRun, ProspectInsightSuggestionReview
        run = ProspectInsightSuggestionRun.objects.get(id=result["run_id"])
        self.assertEqual(run.prospect, self.prospect)
        self.assertEqual(run.input_tokens, 130)
        self.assertEqual(run.evidence_count, 1)
        review = ProspectInsightSuggestionReview.objects.get(run=run)
        self.assertEqual(review.fingerprint, suggestion["fingerprint"])
        self.assertEqual(review.decision, "pending")
        self.assertNotIn("custom ecommerce development", str(run.__dict__))
        self.assertEqual(self.prospect.insights.count(), 0)
        generate.assert_called_once()

    def test_owner_can_review_suggestion_and_metrics_update_without_storing_claim_text(self):
        payload = {
            "suggestions": [{
                "title": "Offers ecommerce development",
                "category": "products_services",
                "content": "The company lists custom ecommerce development.",
                "evidence_id": str(self.evidence.id),
                "supporting_quote": "custom ecommerce development",
                "confidence": 0.8,
            }]
        }
        with patch(
            "core.prospect_views.generate_text",
            return_value=AIResponse(
                text=json.dumps(payload),
                provider="gemini",
                model="gemini-3.8-flash",
                input_tokens=88,
                output_tokens=32,
                total_tokens=120,
            ),
        ):
            generated = self.client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(self.evidence.id)]}),
                content_type="application/json",
            )
        self.assertEqual(generated.status_code, 200, generated.content)
        result = generated.json()
        fingerprint = result["suggestions"][0]["fingerprint"]
        review_url = f"/api/prospects/{self.prospect.id}/insights/suggest/{result['run_id']}/review/"
        accepted = self.client.post(
            review_url,
            data=json.dumps({"fingerprint": fingerprint, "decision": "accepted"}),
            content_type="application/json",
        )
        self.assertEqual(accepted.status_code, 200, accepted.content)
        self.assertEqual(accepted.json()["reviewed_count"], 1)
        self.assertEqual(accepted.json()["accepted_count"], 1)
        self.assertEqual(accepted.json()["rejected_count"], 0)
        self.assertEqual(accepted.json()["acceptance_rate"], 1.0)

        rejected = self.client.post(
            review_url,
            data=json.dumps({"fingerprint": fingerprint, "decision": "rejected"}),
            content_type="application/json",
        )
        self.assertEqual(rejected.status_code, 200, rejected.content)
        self.assertEqual(rejected.json()["accepted_count"], 0)
        self.assertEqual(rejected.json()["rejected_count"], 1)
        self.assertEqual(rejected.json()["acceptance_rate"], 0.0)
        detail = self.client.get(f"/api/prospects/{self.prospect.id}/")
        self.assertEqual(detail.status_code, 200)
        history = detail.json()["suggestion_runs"]
        self.assertEqual(len(history), 1)
        self.assertEqual(history[0]["total_tokens"], 120)
        self.assertEqual(history[0]["quote_grounded_count"], 1)
        self.assertEqual(history[0]["reviewed_count"], 1)
        self.assertEqual(history[0]["accepted_count"], 0)
        self.assertEqual(history[0]["rejected_review_count"], 1)
        self.assertEqual(history[0]["acceptance_rate"], 0.0)

    def test_review_endpoint_is_owner_scoped(self):
        from core.models import ProspectInsightSuggestionRun, ProspectInsightSuggestionReview
        run = ProspectInsightSuggestionRun.objects.create(
            prospect=self.prospect, evidence_count=1, provider="gemini",
            model="gemini-3.8-flash", candidate_count=1, grounded_count=1,
        )
        review = ProspectInsightSuggestionReview.objects.create(
            run=run, evidence=self.evidence, fingerprint="a" * 64,
        )
        self.client.force_login(self.other)
        response = self.client.post(
            f"/api/prospects/{self.prospect.id}/insights/suggest/{run.id}/review/",
            data=json.dumps({"fingerprint": review.fingerprint, "decision": "accepted"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 404)
        review.refresh_from_db()
        self.assertEqual(review.decision, "pending")

    def test_rejects_foreign_evidence_and_more_than_five_ids_before_ai_call(self):
        other_evidence = ProspectEvidence.objects.create(
            prospect=self.other_prospect,
            title="Private evidence",
            content="Private company data.",
        )
        with patch("core.prospect_views.generate_text") as generate:
            foreign = self.client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(other_evidence.id)]}),
                content_type="application/json",
            )
            too_many = self.client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(self.evidence.id)] * 6}),
                content_type="application/json",
            )
        self.assertEqual(foreign.status_code, 400)
        self.assertEqual(too_many.status_code, 400)
        generate.assert_not_called()

    def test_rejects_malformed_category_types_and_quotes_outside_the_sent_excerpt(self):
        hidden_quote = "specific phrase beyond supplied excerpt"
        self.evidence.content = ("x" * 6000) + " " + hidden_quote
        self.evidence.save(update_fields=["content"])
        response_payload = {
            "suggestions": [
                {
                    "title": "Malformed category",
                    "category": [],
                    "content": "Invalid type must be ignored.",
                    "evidence_id": str(self.evidence.id),
                    "supporting_quote": "x" * 20,
                    "confidence": 0.5,
                },
                {
                    "title": "Quote outside submitted text",
                    "category": "industry",
                    "content": "The model was not shown this text.",
                    "evidence_id": str(self.evidence.id),
                    "supporting_quote": hidden_quote,
                    "confidence": 0.5,
                },
            ]
        }
        with patch(
            "core.prospect_views.generate_text",
            return_value=AIResponse(
                text=json.dumps(response_payload),
                provider="gemini",
                model="gemini-3.8-flash",
            ),
        ):
            response = self.client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(self.evidence.id)]}),
                content_type="application/json",
            )
        self.assertEqual(response.status_code, 200, response.content)
        self.assertEqual(response.json()["suggestion_count"], 0)
        self.assertEqual(response.json()["rejected_unsupported"], 2)

    def test_requires_owner_supplied_notes_and_does_not_call_ai_for_empty_evidence(self):
        empty = ProspectEvidence.objects.create(
            prospect=self.prospect,
            title="URL only",
            source_url="https://northstar.example/about",
            content="",
        )
        with patch("core.prospect_views.generate_text") as generate:
            response = self.client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(empty.id)]}),
                content_type="application/json",
            )
        self.assertEqual(response.status_code, 400)
        generate.assert_not_called()

    def test_handles_unconfigured_provider_without_creating_insights(self):
        from core.ai.exceptions import ProviderNotConfigured
        with patch("core.prospect_views.generate_text", side_effect=ProviderNotConfigured("missing")):
            response = self.client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(self.evidence.id)]}),
                content_type="application/json",
            )
        self.assertEqual(response.status_code, 503)
        self.assertEqual(self.prospect.insights.count(), 0)

    def test_production_authentication_and_csrf_are_enforced(self):
        from django.test import Client
        with override_settings(DEBUG=False):
            anonymous = Client()
            response = anonymous.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(self.evidence.id)]}),
                content_type="application/json",
            )
            self.assertEqual(response.status_code, 401)
            csrf_client = Client(enforce_csrf_checks=True)
            csrf_client.force_login(self.owner)
            response = csrf_client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/",
                data=json.dumps({"evidence_ids": [str(self.evidence.id)]}),
                content_type="application/json",
            )
            self.assertEqual(response.status_code, 403)
            review_response = csrf_client.post(
                f"/api/prospects/{self.prospect.id}/insights/suggest/00000000-0000-0000-0000-000000000000/review/",
                data=json.dumps({"fingerprint": "a" * 64, "decision": "accepted"}),
                content_type="application/json",
            )
            self.assertEqual(review_response.status_code, 403)
