
import os
from datetime import timedelta

from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from django.core.management.base import BaseCommand, CommandError
from django.db import transaction
from django.utils import timezone

from warehouse.models import (
    WarehouseLocation,
    Shuttle,
    OccupancyHistory,
)

User = get_user_model()


class Command(BaseCommand):
    help = "Create demo users and warehouse sample data"

    @transaction.atomic
    def handle(self, *args, **options):

        roles = ["Admin", "Auditor", "Technician"]
        groups = {}

        for role in roles:
            groups[role], _ = Group.objects.get_or_create(name=role)

        demo_users = [
            ("ADMIN", "demo_admin", "Admin"),
            ("AUDITOR", "demo_auditor", "Auditor"),
            ("TECHNICIAN", "demo_technician", "Technician"),
        ]

        for env_name, default_username, role in demo_users:
            username = os.environ.get(
                f"EVAL_{env_name}_USERNAME", default_username
            )
            password = os.environ.get(f"EVAL_{env_name}_PASSWORD")

            if not password:
                raise CommandError(
                    f"Please set EVAL_{env_name}_PASSWORD in your .env file."
                )

            user, created = User.objects.get_or_create(
                username=username,
                defaults={"email": f"{username}@example.com"},
            )

            user.is_active = True

            if role == "Admin":
                user.is_staff = True
                user.is_superuser = True

            user.set_password(password)
            user.save()
            user.groups.set([groups[role]])

            action = "Created" if created else "Updated"
            self.stdout.write(f"{action} {role} user: {username}")

        # Create the 5 x 5 warehouse grid
        rows = "ABCDE"

        for row in rows:
            for column in range(1, 6):
                code = f"{row}{column}"
                location_type = "TRANSFER" if code == "A1" else "STORAGE"

                WarehouseLocation.objects.update_or_create(
                    location_code=code,
                    defaults={"location_type": location_type},
                )

        self.stdout.write("Created/verified all 25 warehouse locations.")

        # Create the shuttle if it does not exist
        Shuttle.objects.get_or_create(
            identifier="SHUTTLE-01",
            defaults={
                "status": "IDLE",
                "battery_percentage": 100,
            },
        )

        self.stdout.write("Created/verified shuttle SHUTTLE-01.")

        # Create seven days of occupancy history
        today = timezone.localdate()
        start_date = today - timedelta(days=6)

        OccupancyHistory.objects.filter(
            date__lt=start_date
        ).delete()

        OccupancyHistory.objects.filter(
            date__gt=today
        ).delete()

        current_occupied = WarehouseLocation.objects.filter(
            location_type="STORAGE",
            is_occupied=True,
        ).count()

        sample_counts = [3, 5, 4, 6, 3, 2, current_occupied]

        for index, occupied in enumerate(sample_counts):
            history_date = start_date + timedelta(days=index)

            OccupancyHistory.objects.update_or_create(
                date=history_date,
                defaults={
                    "occupied_count": occupied,
                    "free_count": 24 - occupied,
                },
            )

        self.stdout.write(
            self.style.SUCCESS(
                "Demo data setup completed successfully!"
            )
        )
