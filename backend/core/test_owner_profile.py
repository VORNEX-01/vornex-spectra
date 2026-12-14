import json

from django.contrib.auth import get_user_model
from django.test import TestCase, override_settings

from core.models import OwnerProfile


class OwnerProfileApiTests(TestCase):
    def setUp(self):
        User = get_user_model()
        self.owner = User.objects.create_user(username="profile-owner", password="test-pass-123")
        self.other = User.objects.create_user(username="profile-other", password="test-pass-123")
        self.client.force_login(self.owner)

    def test_get_returns_reviewable_defaults_without_persisting_them(self):
        response = self.client.get("/api/owner-profile/")
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertFalse(data["exists"])
        self.assertFalse(data["confirmed"])
        self.assertEqual(data["brand_name"], "VORNEX")
        self.assertIn("E-commerce websites and online stores", data["services"])
        self.assertIn("Debugging and bug fixing", data["services"])
        self.assertIn("Django", data["technical_stack"])
        self.assertIn("JavaScript", data["technical_stack"])
        self.assertEqual(data["outreach_language"], "en")
        self.assertEqual(data["translation_language"], "fa")
        self.assertFalse(OwnerProfile.objects.filter(owner=self.owner).exists())

    def test_owner_can_save_and_confirm_profile(self):
        payload = {
            "brand_name": "VORNEX",
            "services": ["Company websites", "E-commerce websites"],
            "technical_stack": ["Django", "React", "TypeScript"],
            "preferred_work": ["Complete website builds"],
            "target_markets": ["International clients"],
            "positioning": "Evidence-led full-stack website development.",
            "outreach_language": "en",
            "translation_language": "fa",
            "communication_style": "Professional, concise, specific",
            "do_not_claim": ["No unverified results"],
            "confirm_profile": True,
        }
        response = self.client.put(
            "/api/owner-profile/",
            data=json.dumps(payload),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        data = response.json()
        self.assertTrue(data["exists"])
        self.assertTrue(data["confirmed"])
        profile = OwnerProfile.objects.get(owner=self.owner)
        self.assertEqual(profile.services, payload["services"])
        self.assertEqual(profile.target_markets, payload["target_markets"])
        self.assertIsNotNone(profile.confirmed_at)

    def test_owner_can_revoke_confirmation(self):
        profile = OwnerProfile.objects.create(owner=self.owner, confirmed_at=None)
        response = self.client.put(
            "/api/owner-profile/",
            data=json.dumps({"confirm_profile": False, "positioning": "Updated"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        profile.refresh_from_db()
        self.assertIsNone(profile.confirmed_at)
        self.assertEqual(profile.positioning, "Updated")

    def test_invalid_lists_languages_and_confirmation_are_rejected(self):
        cases = [
            {"services": "not-a-list"},
            {"technical_stack": [12]},
            {"target_markets": [""]},
            {"do_not_claim": ["x" * 161]},
            {"outreach_language": "de"},
            {"translation_language": "es"},
            {"confirm_profile": "yes"},
        ]
        for payload in cases:
            with self.subTest(payload=payload):
                response = self.client.put(
                    "/api/owner-profile/",
                    data=json.dumps(payload),
                    content_type="application/json",
                )
                self.assertEqual(response.status_code, 400)

    def test_profile_is_isolated_between_owners(self):
        response = self.client.put(
            "/api/owner-profile/",
            data=json.dumps({"positioning": "Private owner positioning", "confirm_profile": True}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 200)
        self.client.force_login(self.other)
        other_profile = self.client.get("/api/owner-profile/")
        self.assertEqual(other_profile.status_code, 200)
        self.assertFalse(other_profile.json()["exists"])
        self.assertNotEqual(other_profile.json()["positioning"], "Private owner positioning")
        self.assertEqual(OwnerProfile.objects.filter(owner=self.other).count(), 0)

    @override_settings(DEBUG=False)
    def test_authentication_is_required_even_in_local_development(self):
        self.client.logout()
        response = self.client.get("/api/owner-profile/")
        self.assertEqual(response.status_code, 401)
        response = self.client.put(
            "/api/owner-profile/",
            data=json.dumps({"brand_name": "VORNEX"}),
            content_type="application/json",
        )
        self.assertEqual(response.status_code, 401)
