from django.contrib.auth import get_user_model
from django.contrib.auth.password_validation import validate_password
from rest_framework import serializers
from rest_framework_simplejwt.serializers import TokenObtainPairSerializer

from .models import Profile

User = get_user_model()


class RegisterSerializer(serializers.ModelSerializer):
    password = serializers.CharField(write_only=True, validators=[validate_password])
    role = serializers.ChoiceField(choices=Profile.Role.choices, write_only=True)

    class Meta:
        model = User
        fields = ["id", "username", "email", "password", "role"]
        read_only_fields = ["id"]

    def create(self, validated_data):
        role = validated_data.pop("role")
        user = User.objects.create_user(**validated_data)
        Profile.objects.create(user=user, role=role)
        return user


class RoleTokenSerializer(TokenObtainPairSerializer):
    """Login response also includes the user's role."""

    def validate(self, attrs):
        data = super().validate(attrs)
        profile, _ = Profile.objects.get_or_create(user=self.user)
        data["role"] = profile.role
        data["username"] = self.user.username
        return data