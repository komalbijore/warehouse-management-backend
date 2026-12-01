
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework import serializers
from .models import (
    Pallet,
    WarehouseLocation,
    Shuttle,
    OccupancyHistory,
)

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    role = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = [
            "id",
            "username",
            "email",
            "password",
            "role",
            "is_active",
        ]
        extra_kwargs = {
            "password": {"write_only": True},
        }

    def validate_username(self, value):
        value = value.strip()

        if len(value) < 3:
            raise serializers.ValidationError(
                "Username must contain at least 3 characters."
            )

        if len(value) > 150:
            raise serializers.ValidationError(
                "Username cannot exceed 150 characters."
            )

        return value

    def validate_email(self, value):
        value = value.strip()

        if len(value) > 254:
            raise serializers.ValidationError(
                "Email cannot exceed 254 characters."
            )

        return value

    def validate_password(self, value):
        if len(value) < 12:
            raise serializers.ValidationError(
                "Password must contain at least 12 characters."
            )

        if len(value) > 128:
            raise serializers.ValidationError(
                "Password cannot exceed 128 characters."
            )

        return value

    def validate_role(self, value):
        allowed_roles = ["Admin", "Auditor", "Technician"]

        if value not in allowed_roles:
            raise serializers.ValidationError("Invalid role.")

        # Prevent creating another Admin or assigning Admin role.
        if value == "Admin":
            raise serializers.ValidationError(
                "Admin role cannot be assigned."
            )

        return value

    def to_representation(self, instance):
        data = super().to_representation(instance)

        data["role"] = instance.groups.values_list(
            "name", flat=True
        ).first()

        return data

    def create(self, validated_data):
        role = validated_data.pop("role")
        password = validated_data.pop("password")

        user = User.objects.create_user(
            password=password,
            **validated_data
        )

        user.groups.set([Group.objects.get(name=role)])

        return user

    def update(self, instance, validated_data):
        role = validated_data.pop("role", None)
        password = validated_data.pop("password", None)

        for attribute, value in validated_data.items():
            setattr(instance, attribute, value)

        if password:
            instance.set_password(password)

        instance.save()

        if role:
            instance.groups.set([Group.objects.get(name=role)])

        return instance


class PalletSerializer(serializers.ModelSerializer):

    destination_location_code = serializers.CharField(
        source="destination_location.location_code",
        read_only=True
    )

    class Meta:
        model = Pallet
        fields = [
            "id",
            "pallet_number",
            "barcode",
            "product_name",
            "quantity",
            "destination_location",
            "destination_location_code",
            "created_at",
        ]

        read_only_fields = [
            "id",
            "created_at",
            "destination_location_code",
        ]

    def validate_quantity(self, value):
        if value <= 0:
            raise serializers.ValidationError(
                "Quantity must be greater than zero."
            )

        return value

    def validate_destination_location(self, value):
        if value.location_type == "TRANSFER":
            raise serializers.ValidationError(
                "A pallet cannot be stored at the transfer point."
            )

        if value.is_occupied:
            raise serializers.ValidationError(
                "This storage location is already occupied."
            )

        return value


class WarehouseLocationSerializer(serializers.ModelSerializer):

    pallet = PalletSerializer(read_only=True)

    class Meta:
        model = WarehouseLocation
        fields = [
            "id",
            "location_code",
            "location_type",
            "is_occupied",
            "pallet",
        ]

class ShuttleSerializer(serializers.ModelSerializer):

    class Meta:
        model = Shuttle
        fields = [
            "id",
            "identifier",
            "status",
            "battery_percentage",
        ]

class OccupancyHistorySerializer(serializers.ModelSerializer):

    class Meta:
        model = OccupancyHistory
        fields = [
            "date",
            "occupied_count",
            "free_count",
        ]