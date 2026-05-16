from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import NotificationSettings, DeviceToken
from .serializers import NotificationSettingsSerializer, DeviceTokenSerializer

class NotificationSettingsView(APIView):
    permission_classes = [IsAuthenticated]
    def get(self, request):
        user = request.user
        settings, created = NotificationSettings.objects.get_or_create(user=user)
        return Response({
            "dailyCheckIn": settings.dailyCheckIn,
            "wellnessReminders": settings.wellnessReminders,
            "motivationalQuotes": settings.motivationalQuotes,
            "chatFollowUps": settings.chatFollowUps,
        }, status=status.HTTP_200_OK)

    def put(self, request):
        user = request.user
        serializer = NotificationSettingsSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        notification_settings, created = NotificationSettings.objects.get_or_create(
            user=user,
            defaults={
                'dailyCheckIn': serializer.validated_data.get('dailyCheckIn', True),
                'wellnessReminders': serializer.validated_data.get('wellnessReminders', True),
                'motivationalQuotes': serializer.validated_data.get('motivationalQuotes', True),
                'chatFollowUps': serializer.validated_data.get('chatFollowUps', True),
            }
        )

        if not created:
            notification_settings.dailyCheckIn = serializer.validated_data.get('dailyCheckIn', notification_settings.dailyCheckIn)
            notification_settings.wellnessReminders = serializer.validated_data.get('wellnessReminders', notification_settings.wellnessReminders)
            notification_settings.motivationalQuotes = serializer.validated_data.get('motivationalQuotes', notification_settings.motivationalQuotes)
            notification_settings.chatFollowUps = serializer.validated_data.get('chatFollowUps', notification_settings.chatFollowUps)
            notification_settings.save()

        return Response({
            "message": "Notification settings updated"
        }, status=status.HTTP_200_OK)

class RegisterDeviceView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        serializer = DeviceTokenSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        device_token = serializer.validated_data['deviceToken']
        platform = serializer.validated_data['platform']

        DeviceToken.objects.filter(
            user=user,
            platform=platform
        ).delete()

        DeviceToken.objects.create(
            user=user,
            token=device_token,
            platform=platform
        )

        return Response({
            "message": "Device registered for push notifications"
        }, status=status.HTTP_200_OK)
