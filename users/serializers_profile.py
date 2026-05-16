from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import AccessibilitySettings

User = get_user_model()

class UserProfileSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('name', 'email', 'phone', 'dob', 'profilePicture', 'isPremium', 'has_2fa_enabled')

class UpdateProfileSerializer(serializers.Serializer):
    name = serializers.CharField(required=False)
    phone = serializers.CharField(required=False, allow_blank=True, allow_null=True)
    dob = serializers.DateField(required=False, allow_null=True)

class UpdateProfilePictureSerializer(serializers.Serializer):
    image = serializers.ImageField()

class ChangePasswordSerializer(serializers.Serializer):
    currentPassword = serializers.CharField()
    newPassword = serializers.CharField(min_length=8)

class DataExportSerializer(serializers.Serializer):
    dataTypes = serializers.ListField(
        child=serializers.ChoiceField(choices=['moods', 'chats', 'profile']),
        required=False
    )
