from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Count
from PIL import Image
from io import BytesIO
from django.core.files.uploadedfile import InMemoryUploadedFile
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from moods.models import MoodLog
from chat.models import ChatSession, ChatMessage
from notifications.models import NotificationSettings, DeviceToken
from recommendations.models import UserActivity
from .serializers_profile import (
    UserProfileSerializer, UpdateProfileSerializer, UpdateProfilePictureSerializer,
    ChangePasswordSerializer, DataExportSerializer
)

User = get_user_model()

class UserProfileView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        serializer = UserProfileSerializer(user)
        profile_data = serializer.data

        if user.profilePicture:
            profile_data['profilePicture'] = request.build_absolute_uri(user.profilePicture.url)
        else:
            profile_data['profilePicture'] = None

        if user.dob:
            profile_data['dob'] = user.dob.isoformat()
        else:
            profile_data['dob'] = None

        accessibility_settings = getattr(user, 'accessibility_settings', None)
        if accessibility_settings:
            accessibility_data = {
                'textToSpeech': accessibility_settings.textToSpeech,
                'captionsEnabled': accessibility_settings.captionsEnabled,
                'largeText': accessibility_settings.largeText,
                'highContrast': accessibility_settings.highContrast,
                'reduceMotion': accessibility_settings.reduceMotion,
            }
        else:
            accessibility_data = {}

        total_logs = MoodLog.objects.filter(user=user).count()

        active_days = MoodLog.objects.filter(
            user=user
        ).values('timestamp__date').distinct().count()

        chat_sessions = ChatSession.objects.filter(user=user).count()

        stats = {
            'totalLogs': total_logs,
            'activeDays': active_days,
            'chatSessions': chat_sessions
        }

        return Response({
            "message": "Profile retrieved successfully",
            **profile_data,
            'settings': {
                'privacy': {},
                'accessibility': accessibility_data
            },
            'stats': stats
        }, status=status.HTTP_200_OK)

    def put(self, request):
        user = request.user
        serializer = UpdateProfileSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        if 'name' in serializer.validated_data:
            user.name = serializer.validated_data['name']
        if 'phone' in serializer.validated_data:
            user.phone = serializer.validated_data['phone']
        if 'dob' in serializer.validated_data:
            user.dob = serializer.validated_data['dob']

        user.save()

        return Response({
            "message": "Profile updated"
        }, status=status.HTTP_200_OK)

    def delete(self, request):
        user = request.user

        MoodLog.objects.filter(user=user).delete()
        ChatSession.objects.filter(user=user).delete()
        ChatMessage.objects.filter(session__user=user).delete()
        NotificationSettings.objects.filter(user=user).delete()
        DeviceToken.objects.filter(user=user).delete()
        UserActivity.objects.filter(user=user).delete()

        user.delete()

        return Response({
            "message": "Account deleted successfully"
        }, status=status.HTTP_200_OK)

class ProfilePictureView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        user = request.user
        serializer = UpdateProfilePictureSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        image_file = serializer.validated_data['image']

        img = Image.open(image_file)
        img.thumbnail((500, 500))
        
        # Convert to RGB to handle transparency (RGBA) when saving as JPEG
        if img.mode in ("RGBA", "P"):
            img = img.convert("RGB")

        thumb_io = BytesIO()
        img.save(thumb_io, format='JPEG')
        thumb_io.seek(0)

        new_image = InMemoryUploadedFile(
            thumb_io,
            None,
            f"{user.email}_profile.jpg",
            'image/jpeg',
            thumb_io.getbuffer().nbytes,
            None
        )

        if user.profilePicture:
            user.profilePicture.delete()

        user.profilePicture = new_image
        user.save()

        return Response({
            "message": "Picture updated",
            "imageUrl": request.build_absolute_uri(user.profilePicture.url) if user.profilePicture else None
        }, status=status.HTTP_200_OK)

    def delete(self, request):
        user = request.user
        if user.profilePicture:
            user.profilePicture.delete(save=False)
            user.profilePicture = None
            user.save()
            return Response({"message": "Profile picture removed"}, status=status.HTTP_200_OK)
        return Response({"error": "No profile picture to remove"}, status=status.HTTP_400_BAD_REQUEST)

class ChangePasswordView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request):
        user = request.user
        serializer = ChangePasswordSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        current_password = serializer.validated_data['currentPassword']
        new_password = serializer.validated_data['newPassword']

        if not user.check_password(current_password):
            return Response(
                {"error": "Incorrect current password"},
                status=status.HTTP_400_BAD_REQUEST
            )

        user.set_password(new_password)
        user.save()

        return Response({
            "message": "Password updated successfully"
        }, status=status.HTTP_200_OK)

class DataExportView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        serializer = DataExportSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        data_types = serializer.validated_data.get('dataTypes', ['moods', 'chats', 'profile'])

        export_data = {
            "exportDate": timezone.now().isoformat(),
            "user": {
                "email": user.email,
                "name": user.name,
                "phone": user.phone,
                "dob": user.dob.isoformat() if user.dob else None,
                "isPremium": user.isPremium,
                "createdAt": user.date_joined.isoformat() if hasattr(user, 'date_joined') else None
            }
        }

        if 'moods' in data_types:
            mood_logs = MoodLog.objects.filter(user=user)
            export_data["moods"] = []
            for log in mood_logs:
                export_data["moods"].append({
                    "moodLevel": log.moodLevel,
                    "emotions": log.emotions,
                    "notes": log.notes,
                    "timestamp": log.timestamp.isoformat()
                })

        if 'chats' in data_types:
            chat_sessions = ChatSession.objects.filter(user=user)
            export_data["chats"] = []
            for session in chat_sessions:
                messages = ChatMessage.objects.filter(session=session)
                export_data["chats"].append({
                    "sessionId": session.id,
                    "preview": session.preview,
                    "createdAt": session.createdAt.isoformat(),
                    "messages": [
                        {
                            "role": msg.role,
                            "content": msg.content,
                            "emotionDetected": msg.emotionDetected,
                            "timestamp": msg.timestamp.isoformat()
                        }
                        for msg in messages
                    ]
                })

        if 'profile' in data_types:
            accessibility_settings = getattr(user, 'accessibility_settings', None)
            if accessibility_settings:
                export_data["accessibilitySettings"] = {
                    "textToSpeech": accessibility_settings.textToSpeech,
                    "captionsEnabled": accessibility_settings.captionsEnabled,
                    "largeText": accessibility_settings.largeText,
                    "highContrast": accessibility_settings.highContrast,
                    "reduceMotion": accessibility_settings.reduceMotion,
                }

        return Response({
            "message": "Export started. You will be notified when ready.",
            "statusUrl": f"/api/users/me/export/status/{user.id}" # Simulated status URL
        }, status=status.HTTP_202_ACCEPTED)
