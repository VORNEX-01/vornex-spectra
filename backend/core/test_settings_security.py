import os
import subprocess
import sys
from pathlib import Path

from django.test import SimpleTestCase


BACKEND_DIR = Path(__file__).resolve().parents[1]


class ProductionSettingsSafetyTests(SimpleTestCase):
    def _load_settings(self, secret, hosts, database_url="postgresql://spectra:test-only-password@127.0.0.1/spectra_test"):
        env = os.environ.copy()
        env.update({
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "DJANGO_DEBUG": "false",
            "DJANGO_SECRET_KEY": secret,
            "DJANGO_ALLOWED_HOSTS": hosts,
            "CORS_ALLOWED_ORIGINS": "",
            "CSRF_TRUSTED_ORIGINS": "",
            "DATABASE_URL": database_url,
        })
        return subprocess.run(
            [sys.executable, "-c", "import config.settings as s; print(s.DEBUG, s.SESSION_COOKIE_SECURE, s.CSRF_COOKIE_SECURE, s.CORS_ALLOWED_ORIGINS, s.SECURE_HSTS_SECONDS, s.DATABASES['default']['ENGINE'])"],
            cwd=BACKEND_DIR, env=env, capture_output=True, text=True, timeout=15,
        )

    def test_production_requires_explicit_secret_key(self):
        result = self._load_settings("", "spectra.example.com")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY must be configured", result.stderr)

    def test_production_requires_explicit_allowed_hosts(self):
        result = self._load_settings("test-only-secret", "")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_ALLOWED_HOSTS must be configured", result.stderr)

    def test_production_requires_database_url(self):
        result = self._load_settings("test-only-secret", "spectra.example.com", "")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DATABASE_URL must be configured", result.stderr)

    def test_production_uses_postgresql_and_secure_cookie_defaults(self):
        result = self._load_settings("test-only-secret", "spectra.example.com")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "False True True [] 0 django.db.backends.postgresql")

    def test_debug_mode_defaults_to_sqlite_and_local_vite_origins(self):
        env = os.environ.copy()
        env.update({
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "DJANGO_DEBUG": "true",
            "DJANGO_SECRET_KEY": "",
            "DJANGO_ALLOWED_HOSTS": "",
            "DATABASE_URL": "",
            "CSRF_TRUSTED_ORIGINS": "",
        })
        result = subprocess.run(
            [sys.executable, "-c", "import config.settings as s; print(s.DATABASES['default']['ENGINE'], s.CSRF_TRUSTED_ORIGINS)"],
            cwd=BACKEND_DIR, env=env, capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "django.db.backends.sqlite3 ['http://localhost:5173', 'http://127.0.0.1:5173']")
