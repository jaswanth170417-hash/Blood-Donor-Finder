import secrets

from django.conf import settings
from django.contrib.auth.models import User
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction

from accounts.models import UserProfile


class Command(BaseCommand):
    help = "Create temporary local test accounts for each application role."

    def handle(self, *args, **options):
        if not settings.DEBUG:
            raise CommandError("Test accounts can only be created when DEBUG=True.")

        roles = [*UserProfile.ROLE_CHOICES, ("admin", "Administrator")]
        with transaction.atomic():
            for role, label in roles:
                username = f"test_{role}"
                if User.objects.filter(username=username).exists():
                    self.stdout.write(self.style.WARNING(f"Skipped existing account: {username}"))
                    continue

                password = secrets.token_urlsafe(18)
                user = User.objects.create_user(
                    username=username,
                    email=f"{username}@example.test",
                    password=password,
                    is_staff=role == "admin",
                )
                if role != "admin":
                    UserProfile.objects.create(user=user, role=role)
                self.stdout.write(
                    self.style.SUCCESS(
                        f"{label}: username={username} password={password}"
                    )
                )

