from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from django.db import IntegrityError, transaction
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from apps.organizations.models import Organization

User = get_user_model()


class UserSerializer(serializers.ModelSerializer):
    organization_name = serializers.CharField(source="organization.name", read_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "organization", "organization_name")
        read_only_fields = ("id",)


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    organization_name = serializers.CharField(write_only=True)

    class Meta:
        model = User
        fields = ("id", "username", "email", "password", "organization_name")

    def validate_organization_name(self, value):
        # Signing up always creates a new tenant: joining an existing one by
        # typing its name would expose all of its templates and documents.
        if Organization.objects.filter(name__iexact=value).exists():
            raise serializers.ValidationError(
                "An organization with this name already exists."
            )
        return value

    def create(self, validated_data):
        org_name = validated_data.pop("organization_name")
        password = validated_data.pop("password")
        try:
            # Organization and user are created together or not at all.
            with transaction.atomic():
                organization = Organization.objects.create(name=org_name)
                user = User(organization=organization, **validated_data)
                user.set_password(password)
                user.save()
        except IntegrityError:
            # Same name registered concurrently: the DB constraint caught it.
            raise serializers.ValidationError(
                {"organization_name": ["An organization with this name already exists."]}
            )
        return user


class CustomTokenObtainPairSerializer(TokenObtainPairSerializer):
    """Adds a bit of user info directly in the token response so the
    frontend doesn't need a second call right after login."""

    def validate(self, attrs):
        data = super().validate(attrs)
        data["user"] = UserSerializer(self.user).data
        return data
