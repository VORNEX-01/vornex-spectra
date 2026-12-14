import os

from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.core.management.base import BaseCommand, CommandError


class Command(BaseCommand):
    help = "Create the configured Spectra owner account once, if it does not exist."

    def handle(self, *args, **options):
        username = os.environ.get("SPECTRA_OWNER_USERNAME", "").strip()
        password = os.environ.get("SPECTRA_OWNER_PASSWORD", "")

        if not username and not password:
            self.stdout.write("Owner bootstrap skipped: credentials are not configured.")
            return

        if not username or not password:
            raise CommandError(
                "Both SPECTRA_OWNER_USERNAME and SPECTRA_OWNER_PASSWORD must be configured."
            )

        User = get_user_model()
        user = User.objects.filter(username=username).first()

        if user:
            if not user.is_superuser or not user.is_staff:
                raise CommandError(
                    "The configured owner username already exists but is not a superuser. "
                    "No account permissions or password were changed."
                )
            self.stdout.write("Configured owner account already exists; no changes made.")
            return

        try:
            validate_password(password)
        except Exception as exc:
            raise CommandError(f"Owner password failed validation: {exc}") from exc

        User.objects.create_superuser(username=username, password=password)
        self.stdout.write("Configured owner superuser created successfully.")
