from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import UserProfile


class Command(BaseCommand):
    help = "Create local SQLite demo accounts for each application role."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Test accounts can only be created when DEBUG=True.")
        if settings.DATABASES["default"]["ENGINE"] != "django.db.backends.sqlite3":
            raise CommandError("Demo accounts can only be created in a local SQLite database.")

        demo_accounts = [
            ("donor", "donor123", "donor", "Blood donor"),
            ("patient", "patient123", "requester", "Blood requester / patient"),
            ("hospital", "hospital123", "hospital", "Hospital / organization"),
            ("admin", "admin123", None, "Administrator"),
        ]
        with transaction.atomic():
            for username, password, role, label in demo_accounts:
                if User.objects.filter(username=username).exists():
                    self.stdout.write(self.style.WARNING(f"Skipped existing account: {username}"))
                    continue

                user = User.objects.create_user(
                    username=username,
                    email=f"{username}@example.test",
                    password=password,
                    is_staff=role is None,
                )
                if role:
                    UserProfile.objects.create(user=user, role=role)
                self.stdout.write(
                    self.style.SUCCESS(
                        f"{label}: username={username} password={password}"
                    )
                )

