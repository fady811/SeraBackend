from rest_framework import serializers
from .models import NotificationSettings, DeviceToken

class NotificationSettingsSerializer(serializers.ModelSerializer):
    class Meta:
        model = NotificationSettings
        fields = ('dailyCheckIn', 'wellnessReminders', 'motivationalQuotes', 'chatFollowUps')

class DeviceTokenSerializer(serializers.Serializer):
    deviceToken = serializers.CharField(max_length=255)
    platform = serializers.ChoiceField(choices=['ios', 'android'])
