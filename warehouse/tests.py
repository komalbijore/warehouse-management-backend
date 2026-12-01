
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework.test import APITestCase
from rest_framework import status

from .models import WarehouseLocation, Pallet, OccupancyHistory, Shuttle

User = get_user_model()


class WarehouseAPITests(APITestCase):

    def setUp(self):
        admin_group, _ = Group.objects.get_or_create(name="Admin")
        auditor_group, _ = Group.objects.get_or_create(name="Auditor")
        technician_group, _ = Group.objects.get_or_create(name="Technician")

        self.admin = User.objects.create_user(
            username="test_admin",
            password="TestAdmin123!"
        )
        self.admin.groups.add(admin_group)

        self.auditor = User.objects.create_user(
            username="test_auditor",
            password="TestAuditor123!"
        )
        self.auditor.groups.add(auditor_group)

        self.technician = User.objects.create_user(
            username="test_technician",
            password="TestTechnician123!"
        )
        self.technician.groups.add(technician_group)

        self.location = WarehouseLocation.objects.create(
            location_code="A2",
            location_type="STORAGE",
            is_occupied=False
        )

        WarehouseLocation.objects.get_or_create(
            location_code="A1",
            defaults={"location_type": "TRANSFER"}
        )

        Shuttle.objects.get_or_create(
            identifier="SHUTTLE-01",
            defaults={
                "status": "IDLE",
                "battery_percentage": 100
            }
        )

    def test_admin_can_view_users(self):
        self.client.force_authenticate(user=self.admin)

        response = self.client.get("/api/auth/users/")

        self.assertEqual(response.status_code, status.HTTP_200_OK)

    def test_auditor_can_view_locations_and_dashboard(self):
        self.client.force_authenticate(user=self.auditor)

        locations = self.client.get("/api/auth/warehouse/locations/")
        dashboard = self.client.get("/api/auth/warehouse/dashboard/")

        self.assertEqual(locations.status_code, status.HTTP_200_OK)
        self.assertEqual(dashboard.status_code, status.HTTP_200_OK)

    def test_auditor_cannot_load_pallet(self):
        self.client.force_authenticate(user=self.auditor)

        response = self.client.post(
            "/api/auth/warehouse/pallets/",
            {
                "pallet_number": "PAL-TEST",
                "barcode": "BAR-TEST",
                "product_name": "Laptop",
                "quantity": 10,
                "destination_location": self.location.id
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_technician_cannot_view_users(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.get("/api/auth/users/")

        self.assertEqual(response.status_code, status.HTTP_403_FORBIDDEN)

    def test_technician_can_load_and_unload_pallet(self):
        self.client.force_authenticate(user=self.technician)

        response = self.client.post(
            "/api/auth/warehouse/pallets/",
            {
                "pallet_number": "PAL-001",
                "barcode": "BAR-001",
                "product_name": "Laptop",
                "quantity": 10,
                "destination_location": self.location.id
            },
            format="json"
        )

        self.assertEqual(response.status_code, status.HTTP_201_CREATED)

        self.location.refresh_from_db()
        self.assertTrue(self.location.is_occupied)

        pallet_id = response.data["id"]

        unload_response = self.client.delete(
            f"/api/auth/warehouse/pallets/{pallet_id}/unload/"
        )

        self.assertEqual(unload_response.status_code, status.HTTP_200_OK)

        self.location.refresh_from_db()
        self.assertFalse(self.location.is_occupied)

        self.assertFalse(Pallet.objects.filter(id=pallet_id).exists())

    def test_cannot_load_pallet_into_occupied_location(self):
        self.client.force_authenticate(user=self.technician)

        Pallet.objects.create(
            pallet_number="PAL-EXISTING",
            barcode="BAR-EXISTING",
            product_name="Monitor",
            quantity=5,
            destination_location=self.location
        )

        self.location.is_occupied = True
        self.location.save()

        response = self.client.post(
            "/api/auth/warehouse/pallets/",
            {
                "pallet_number": "PAL-NEW",
                "barcode": "BAR-NEW",
                "product_name": "Keyboard",
                "quantity": 5,
                "destination_location": self.location.id
            },
            format="json"
        )

        self.assertEqual(
            response.status_code,
            status.HTTP_400_BAD_REQUEST
        )
