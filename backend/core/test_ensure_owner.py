from io import StringIO
from unittest.mock import patch

from django.contrib.auth import get_user_model
from django.core.management import call_command, CommandError
from django.test import TestCase


class EnsureOwnerCommandTests(TestCase):
    def test_creates_configured_superuser(self):
        with patch.dict(
            "os.environ",
            {
                "SPECTRA_OWNER_USERNAME": "vornex-01",
                "SPECTRA_OWNER_PASSWORD": "X7!qP9#vT2@Lm4$zR8&kW6",
            },
        ):
            call_command("ensure_owner", stdout=StringIO())

        user = get_user_model().objects.get(username="vornex-01")
        self.assertTrue(user.is_staff)
        self.assertTrue(user.is_superuser)
        self.assertTrue(user.check_password("X7!qP9#vT2@Lm4$zR8&kW6"))

    def test_existing_superuser_is_not_modified(self):
        User = get_user_model()
        user = User.objects.create_user(
            username="vornex-01",
            password="Original-Strong-Password-2026!",
            is_staff=True,
            is_superuser=True,
        )
        with patch.dict(
            "os.environ",
            {
                "SPECTRA_OWNER_USERNAME": "vornex-01",
                "SPECTRA_OWNER_PASSWORD": "Different-Strong-Password-2026!",
            },
        ):
            call_command("ensure_owner", stdout=StringIO())

        user.refresh_from_db()
        self.assertTrue(user.check_password("Original-Strong-Password-2026!"))
        self.assertFalse(user.check_password("Different-Strong-Password-2026!"))

    def test_existing_non_superuser_is_not_elevated(self):
        get_user_model().objects.create_user(username="vornex-01", password="ordinary-password")
        with patch.dict(
            "os.environ",
            {
                "SPECTRA_OWNER_USERNAME": "vornex-01",
                "SPECTRA_OWNER_PASSWORD": "X7!qP9#vT2@Lm4$zR8&kW6",
            },
        ):
            with self.assertRaises(CommandError):
                call_command("ensure_owner", stdout=StringIO())

        user = get_user_model().objects.get(username="vornex-01")
        self.assertFalse(user.is_staff)
        self.assertFalse(user.is_superuser)

    def test_missing_credentials_skip_without_creating_user(self):
        with patch.dict("os.environ", {}, clear=True):
            call_command("ensure_owner", stdout=StringIO())
        self.assertFalse(get_user_model().objects.filter(username="vornex-01").exists())
