from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Count, Q
from django.http import HttpResponse
import csv
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.contrib.auth import get_user_model
from .permissions import IsAdminUser
from .models import AIModelConfig, BackupLog
from .serializers import (
    UserListSerializer, UserDetailSerializer, UpdateUserStatusSerializer,
    AIModelConfigSerializer, BackupLogSerializer
)
from moods.models import MoodLog
from chat.models import ChatMessage

User = get_user_model()

class UsersListView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        page = int(request.query_params.get('page', 1))
        limit = int(request.query_params.get('limit', 20))

        users = User.objects.all().order_by('-date_joined')
        total_count = users.count()

        start = (page - 1) * limit
        end = start + limit
        users_page = users[start:end]

        serializer = UserListSerializer(users_page, many=True)

        total_pages = (total_count + limit - 1) // limit

        return Response({
            "message": "Users retrieved successfully",
            "data": {
                "users": serializer.data,
                "totalPages": total_pages
            }
        }, status=status.HTTP_200_OK)

class UserDetailView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = UserDetailSerializer(user)

        return Response({
            "message": "User details retrieved successfully",
            "data": serializer.data
        }, status=status.HTTP_200_OK)

class UserStatusUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def patch(self, request, user_id):
        try:
            user = User.objects.get(id=user_id)
        except User.DoesNotExist:
            return Response(
                {"error": "User not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = UpdateUserStatusSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user.status = serializer.validated_data['status']
        user.save()

        return Response({
            "message": "User status updated"
        }, status=status.HTTP_200_OK)

class AnalyticsDashboardView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        total_users = User.objects.count()
        premium_subscribers = User.objects.filter(isPremium=True).count()

        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        chat_interactions_today = ChatMessage.objects.filter(
            timestamp__gte=today_start
        ).count()

        return Response({
            "message": "Analytics retrieved successfully",
            "data": {
                "totalUsers": total_users,
                "premiumSubscribers": premium_subscribers,
                "chatInteractionsToday": chat_interactions_today
            }
        }, status=status.HTTP_200_OK)

class ExportReportsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        users = User.objects.all()

        response = HttpResponse(content_type='text/csv')
        response['Content-Disposition'] = 'attachment; filename="users_report.csv"'

        writer = csv.writer(response)
        writer.writerow(['ID', 'Email', 'IsPremium', 'Status', 'TotalMoodLogs', 'JoinedAt'])

        for user in users:
            total_mood_logs = MoodLog.objects.filter(user=user).count()
            writer.writerow([
                user.id,
                user.email,
                user.isPremium,
                user.status,
                total_mood_logs,
                user.date_joined.isoformat() if hasattr(user, 'date_joined') else ''
            ])

        return response

class AIModelUpdateView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def put(self, request):
        serializer = AIModelConfigSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        config, created = AIModelConfig.objects.get_or_create(
            id=1,
            defaults={
                'modelName': serializer.validated_data.get('modelName', 'llama-3.3-70b-versatile'),
                'temperature': serializer.validated_data.get('temperature', 0.7),
                'systemPrompt': serializer.validated_data.get('systemPrompt', 'You are SERA (Supportive Emotional Response Assistant), an empathetic mental health assistant.')
            }
        )

        if not created:
            config.modelName = serializer.validated_data.get('modelName', config.modelName)
            config.temperature = serializer.validated_data.get('temperature', config.temperature)
            config.systemPrompt = serializer.validated_data.get('systemPrompt', config.systemPrompt)
            config.save()

        return Response({
            "message": "AI model updated successfully"
        }, status=status.HTTP_200_OK)

class BackupsView(APIView):
    permission_classes = [IsAuthenticated, IsAdminUser]

    def get(self, request):
        backups = BackupLog.objects.all().order_by('-date')

        last_backup = backups.first()
        last_backup_date = last_backup.date.isoformat() if last_backup else None
        last_backup_status = last_backup.status if last_backup else None

        serializer = BackupLogSerializer(backups, many=True)

        return Response({
            "message": "Backup status retrieved successfully",
            "data": {
                "lastBackup": last_backup_date,
                "status": last_backup_status,
                "history": serializer.data
            }
        }, status=status.HTTP_200_OK)
