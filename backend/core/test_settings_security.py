import os
import subprocess
import sys
from pathlib import Path

from django.test import SimpleTestCase


BACKEND_DIR = Path(__file__).resolve().parents[1]


class ProductionSettingsSafetyTests(SimpleTestCase):
    def _load_settings(self, secret, hosts):
        env = os.environ.copy()
        env.update({
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "DJANGO_DEBUG": "false",
            "DJANGO_SECRET_KEY": secret,
            "DJANGO_ALLOWED_HOSTS": hosts,
            "CORS_ALLOWED_ORIGINS": "",
            "CSRF_TRUSTED_ORIGINS": "",
            "DB_ENGINE": "postgres",
            "DB_NAME": "spectra_test",
            "DB_USER": "spectra_test",
            "DB_PASSWORD": "test-only-password",
            "DB_HOST": "127.0.0.1",
        })
        return subprocess.run(
            [
                sys.executable,
                "-c",
                "import config.settings as s; print(s.DEBUG, s.SESSION_COOKIE_SECURE, s.CSRF_COOKIE_SECURE, s.CORS_ALLOWED_ORIGINS, s.SECURE_HSTS_SECONDS, s.REST_FRAMEWORK['DEFAULT_PERMISSION_CLASSES'])",
            ],
            cwd=BACKEND_DIR,
            env=env,
            capture_output=True,
            text=True,
            timeout=15,
        )

    def test_production_requires_explicit_secret_key(self):
        result = self._load_settings("", "spectra.example.com")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_SECRET_KEY must be configured", result.stderr)

    def test_production_requires_explicit_allowed_hosts(self):
        result = self._load_settings("test-only-secret", "")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DJANGO_ALLOWED_HOSTS must be configured", result.stderr)

    def test_production_uses_secure_cookie_defaults_and_no_local_cors_origin(self):
        result = self._load_settings("test-only-secret", "spectra.example.com")
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "False True True [] 0 ['rest_framework.permissions.IsAuthenticated']")



    def test_production_rejects_sqlite_database(self):
        env = os.environ.copy()
        env.update({
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "DJANGO_DEBUG": "false",
            "DJANGO_SECRET_KEY": "test-only-secret",
            "DJANGO_ALLOWED_HOSTS": "spectra.example.com",
            "DB_ENGINE": "sqlite",
        })
        result = subprocess.run(
            [sys.executable, "-c", "import config.settings"],
            cwd=BACKEND_DIR, env=env, capture_output=True, text=True, timeout=15,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DB_ENGINE must be postgres", result.stderr)

    def test_production_requires_complete_postgres_settings(self):
        env = os.environ.copy()
        env.update({
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "DJANGO_DEBUG": "false",
            "DJANGO_SECRET_KEY": "test-only-secret",
            "DJANGO_ALLOWED_HOSTS": "spectra.example.com",
            "DB_ENGINE": "postgres",
            "DB_NAME": "",
            "DB_USER": "",
            "DB_PASSWORD": "",
            "DB_HOST": "",
        })
        result = subprocess.run(
            [sys.executable, "-c", "import config.settings"],
            cwd=BACKEND_DIR, env=env, capture_output=True, text=True, timeout=15,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("Production PostgreSQL settings are incomplete", result.stderr)

    def test_invalid_database_engine_is_rejected(self):
        env = os.environ.copy()
        env.update({
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "DJANGO_DEBUG": "true",
            "DB_ENGINE": "mysql",
        })
        result = subprocess.run(
            [sys.executable, "-c", "import config.settings"],
            cwd=BACKEND_DIR, env=env, capture_output=True, text=True, timeout=15,
        )
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("DB_ENGINE must be either sqlite or postgres", result.stderr)

    def test_debug_mode_trusts_only_local_vite_origins_by_default(self):
        env = os.environ.copy()
        env.update({
            "DJANGO_SETTINGS_MODULE": "config.settings",
            "DJANGO_DEBUG": "true",
            "DJANGO_SECRET_KEY": "",
            "DJANGO_ALLOWED_HOSTS": "",
            "CSRF_TRUSTED_ORIGINS": "",
        })
        result = subprocess.run(
            [sys.executable, "-c", "import config.settings as s; print(s.CSRF_TRUSTED_ORIGINS)"],
            cwd=BACKEND_DIR, env=env, capture_output=True, text=True, timeout=15,
        )
        self.assertEqual(result.returncode, 0, result.stderr)
        self.assertEqual(result.stdout.strip(), "['http://localhost:5173', 'http://127.0.0.1:5173']")
