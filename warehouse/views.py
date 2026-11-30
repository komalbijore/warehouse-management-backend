# from django.shortcuts import render

# # Create your views here.

# from .serializers import UserSerializer
# from .permissions import IsAdminRole
# from django.contrib.auth import get_user_model
# from rest_framework import generics

# User = get_user_model()
# from rest_framework.views import APIView
# from rest_framework.response import Response
# from rest_framework.permissions import IsAuthenticated
# from .permissions import IsAdminRole

from django.contrib.auth import get_user_model
from django.db import transaction

from rest_framework import generics
from rest_framework.views import APIView
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.exceptions import ValidationError

from .serializers import (
    UserSerializer,
    PalletSerializer,
    WarehouseLocationSerializer,
    ShuttleSerializer,
    OccupancyHistorySerializer,
)
from .permissions import IsAdminRole, IsAdminOrTechnician

from .models import (
    Pallet,
    WarehouseLocation,
    Shuttle,
    OccupancyHistory,
)
from datetime import timedelta
from django.utils import timezone
User = get_user_model()

class CurrentUserView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        groups = user.groups.values_list("name", flat=True)

        role = groups.first() if groups.exists() else None

        return Response({
            "id": user.id,
            "username": user.username,
            "email": user.email,
            "role": role,
            "is_authenticated": True,
        })


class AdminTestView(APIView):
    permission_classes = [IsAdminRole]

    def get(self, request):
        return Response({
            "message": "Admin access granted!"
        })


class UserListCreateView(generics.ListCreateAPIView):
    queryset = User.objects.all().order_by("id")
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]


class UserDetailView(generics.RetrieveUpdateAPIView):
    queryset = User.objects.all()
    serializer_class = UserSerializer
    permission_classes = [IsAdminRole]


class PalletListCreateView(generics.ListCreateAPIView):

    queryset = Pallet.objects.all()
    serializer_class = PalletSerializer

    def get_permissions(self):
        if self.request.method == "POST":
            return [IsAdminOrTechnician()]

        return [IsAuthenticated()]

    def perform_create(self, serializer):
        with transaction.atomic():
            location = serializer.validated_data["destination_location"]

            location = WarehouseLocation.objects.select_for_update().get(
                id=location.id
            )

            if location.is_occupied:
                raise ValidationError(
                    "This storage location is already occupied."
                )

            serializer.save(destination_location=location)

            location.is_occupied = True
            location.save(update_fields=["is_occupied"])


class PalletUnloadView(generics.DestroyAPIView):
    queryset = Pallet.objects.select_related("destination_location")
    serializer_class = PalletSerializer
    permission_classes = [IsAdminOrTechnician]

    def perform_destroy(self, instance):
        with transaction.atomic():
            location = WarehouseLocation.objects.select_for_update().get(
                id=instance.destination_location_id
            )

            instance.delete()

            location.is_occupied = False
            location.save(update_fields=["is_occupied"])

    def destroy(self, request, *args, **kwargs):
        instance = self.get_object()
        pallet_number = instance.pallet_number

        self.perform_destroy(instance)

        return Response({
            "message": f"Pallet {pallet_number} unloaded successfully.",
            "status": "success"
        }, status=200)


class WarehouseLocationListView(generics.ListAPIView):
    queryset = WarehouseLocation.objects.all().order_by("id")
    serializer_class = WarehouseLocationSerializer
    permission_classes = [IsAuthenticated]

class ShuttleStatusView(generics.ListAPIView):
    queryset = Shuttle.objects.all()
    serializer_class = ShuttleSerializer
    permission_classes = [IsAuthenticated]


class AuditorDashboardView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        is_admin_or_auditor = request.user.groups.filter(
            name__in=["Admin", "Auditor"]
        ).exists()

        if not is_admin_or_auditor:
            return Response(
                {"detail": "You do not have permission to access this dashboard."},
                status=403
            )

        total_locations = WarehouseLocation.objects.filter(
            location_type="STORAGE"
        ).count()

        occupied_count = WarehouseLocation.objects.filter(
            location_type="STORAGE",
            is_occupied=True
        ).count()

        free_count = total_locations - occupied_count

        today = timezone.localdate()
        start_date = today - timedelta(days=6)

        history = OccupancyHistory.objects.filter(
            date__range=[start_date, today]
        ).order_by("date")

        return Response({
            "total_locations": total_locations,
            "occupied_count": occupied_count,
            "free_count": free_count,
            "history": OccupancyHistorySerializer(
                history,
                many=True
            ).data
        })