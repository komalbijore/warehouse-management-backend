
from django.contrib.auth import get_user_model
from django.contrib.auth.models import Group
from rest_framework import serializers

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

    def validate_role(self, value):
        allowed_roles = ["Admin", "Auditor", "Technician"]

        if value not in allowed_roles:
            raise serializers.ValidationError("Invalid role.")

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
