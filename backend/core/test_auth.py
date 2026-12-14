import json
from django.contrib.auth import get_user_model
from django.test import Client, TestCase, override_settings
from django.core.cache import cache


@override_settings(DEBUG=False, ALLOWED_HOSTS=["testserver"], CACHES={"default": {"BACKEND": "django.core.cache.backends.locmem.LocMemCache", "LOCATION": "auth-tests"}})
class OwnerAuthenticationAPITests(TestCase):
    def setUp(self):
        cache.clear()
        self.user = get_user_model().objects.create_user(
            username="spectra-owner", password="Strong-test-pass-92!"
        )
        self.client = Client(enforce_csrf_checks=True)

    def csrf_headers(self):
        response = self.client.get("/api/auth/session/")
        self.assertEqual(response.status_code, 200)
        token = response.json()["csrf_token"]
        return {"HTTP_X_CSRFTOKEN": token}

    def test_session_endpoint_sets_csrf_and_reports_anonymous_state(self):
        response = self.client.get("/api/auth/session/")
        self.assertEqual(response.status_code, 200)
        self.assertFalse(response.json()["authenticated"])
        self.assertIn("csrftoken", response.cookies)

    def test_login_requires_csrf_and_authenticates_valid_owner(self):
        no_csrf = self.client.post(
            "/api/auth/login/",
            data=json.dumps({"username": "spectra-owner", "password": "Strong-test-pass-92!"}),
            content_type="application/json",
        )
        self.assertEqual(no_csrf.status_code, 403)
        response = self.client.post(
            "/api/auth/login/",
            data=json.dumps({"username": "spectra-owner", "password": "Strong-test-pass-92!"}),
            content_type="application/json",
            **self.csrf_headers(),
        )
        self.assertEqual(response.status_code, 200, response.content)
        self.assertTrue(response.json()["authenticated"])
        self.assertEqual(response.json()["username"], "spectra-owner")
        self.assertTrue(self.client.get("/api/auth/session/").json()["authenticated"])

    def test_invalid_credentials_return_generic_error(self):
        response = self.client.post(
            "/api/auth/login/",
            data=json.dumps({"username": "spectra-owner", "password": "wrong"}),
            content_type="application/json",
            **self.csrf_headers(),
        )
        self.assertEqual(response.status_code, 401)
        self.assertEqual(response.json()["error"], "invalid_credentials")

    def test_logout_requires_csrf_and_ends_session(self):
        self.client.force_login(self.user)
        no_csrf = self.client.post("/api/auth/logout/")
        self.assertEqual(no_csrf.status_code, 403)
        response = self.client.post("/api/auth/logout/", **self.csrf_headers())
        self.assertEqual(response.status_code, 200)
        self.assertFalse(self.client.get("/api/auth/session/").json()["authenticated"])

    def test_login_rejects_malformed_and_missing_credentials(self):
        malformed = self.client.post("/api/auth/login/", data="{", content_type="application/json", **self.csrf_headers())
        self.assertEqual(malformed.status_code, 400)
        missing = self.client.post("/api/auth/login/", data="{}", content_type="application/json", **self.csrf_headers())
        self.assertEqual(missing.status_code, 400)


    def test_login_is_rate_limited_after_five_failed_attempts(self):
        for attempt in range(5):
            response = self.client.post(
                "/api/auth/login/",
                data=json.dumps({"username": "spectra-owner", "password": "wrong"}),
                content_type="application/json",
                **self.csrf_headers(),
            )
            self.assertEqual(response.status_code, 401, attempt)
        blocked = self.client.post(
            "/api/auth/login/",
            data=json.dumps({"username": "spectra-owner", "password": "wrong"}),
            content_type="application/json",
            **self.csrf_headers(),
        )
        self.assertEqual(blocked.status_code, 429)
        self.assertEqual(blocked["Retry-After"], "900")
        self.assertEqual(blocked.json()["error"], "too_many_attempts")

    def test_successful_login_clears_failed_attempt_counters(self):
        for _ in range(4):
            response = self.client.post(
                "/api/auth/login/",
                data=json.dumps({"username": "spectra-owner", "password": "wrong"}),
                content_type="application/json",
                **self.csrf_headers(),
            )
            self.assertEqual(response.status_code, 401)
        valid = self.client.post(
            "/api/auth/login/",
            data=json.dumps({"username": "spectra-owner", "password": "Strong-test-pass-92!"}),
            content_type="application/json",
            **self.csrf_headers(),
        )
        self.assertEqual(valid.status_code, 200)
        self.client.post("/api/auth/logout/", **self.csrf_headers())
        next_attempt = self.client.post(
            "/api/auth/login/",
            data=json.dumps({"username": "spectra-owner", "password": "wrong"}),
            content_type="application/json",
            **self.csrf_headers(),
        )
        self.assertEqual(next_attempt.status_code, 401)

    def test_ip_limit_applies_across_different_usernames(self):
        for index in range(5):
            response = self.client.post(
                "/api/auth/login/",
                data=json.dumps({"username": f"unknown-{index}", "password": "wrong"}),
                content_type="application/json",
                **self.csrf_headers(),
            )
            self.assertEqual(response.status_code, 401)
        blocked = self.client.post(
            "/api/auth/login/",
            data=json.dumps({"username": "another-username", "password": "wrong"}),
            content_type="application/json",
            **self.csrf_headers(),
        )
        self.assertEqual(blocked.status_code, 429)
