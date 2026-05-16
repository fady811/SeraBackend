from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import MoodLog
from .serializers import (
    MoodLogSerializer, CreateMoodLogSerializer, UpdateMoodLogSerializer
)

class MoodLogView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = CreateMoodLogSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        today = timezone.now().date()

        # Check if already logged today
        if MoodLog.objects.filter(user=user, date=today).exists():
            return Response(
                {"error": "You have already logged your mood for today."},
                status=status.HTTP_400_BAD_REQUEST
            )

        mood_level = serializer.validated_data['moodLevel']
        emotions = serializer.validated_data.get('emotions', [])
        notes = serializer.validated_data.get('notes', '')
        
        try:
            mood_log = MoodLog.objects.create(
                user=user,
                moodLevel=mood_level,
                emotions=emotions,
                notes=notes,
                date=today
            )
        except Exception:
            # Handle race conditions (IntegrityError)
            return Response(
                {"error": "You have already logged your mood for today."},
                status=status.HTTP_400_BAD_REQUEST
            )

        current_streak = self._calculate_streak(user)
        is_new_record = self._check_if_new_record(user, mood_level)

        return Response({
            "message": "Mood logged successfully",
            "currentStreak": current_streak,
            "isNewRecord": is_new_record
        }, status=status.HTTP_201_CREATED)

    def get(self, request):
        user = request.user
        start_date = request.query_params.get('startDate')
        end_date = request.query_params.get('endDate')

        mood_logs = MoodLog.objects.filter(user=user)

        if start_date:
            try:
                start_date = datetime.fromisoformat(start_date.replace('Z', '+00:00'))
                mood_logs = mood_logs.filter(timestamp__gte=start_date)
            except ValueError:
                return Response(
                    {"error": "Invalid startDate format. Use ISO-8601 format."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        if end_date:
            try:
                end_date = datetime.fromisoformat(end_date.replace('Z', '+00:00'))
                mood_logs = mood_logs.filter(timestamp__lte=end_date)
            except ValueError:
                return Response(
                    {"error": "Invalid endDate format. Use ISO-8601 format."},
                    status=status.HTTP_400_BAD_REQUEST
                )

        mood_logs = mood_logs.order_by('-timestamp')

        logs_data = []
        for log in mood_logs:
            logs_data.append({
                "id": log.id,
                "moodLevel": log.moodLevel,
                "emotions": log.emotions,
                "notes": log.notes,
                "date": log.timestamp.isoformat()
            })

        return Response({
            "message": "Mood history retrieved successfully",
            "logs": logs_data
        }, status=status.HTTP_200_OK)

    def _calculate_streak(self, user):
        today = timezone.now().date()
        yesterday = today - timedelta(days=1)

        mood_logs = MoodLog.objects.filter(user=user).order_by('-timestamp')
        
        if not mood_logs.exists():
            return 0

        last_log_date = mood_logs.first().timestamp.date()
        
        if last_log_date == today:
            streak = 1
            current_date = today
        elif last_log_date == yesterday:
            streak = 1
            current_date = yesterday
        else:
            return 0

        for log in mood_logs[1:]:
            log_date = log.timestamp.date()
            expected_date = current_date - timedelta(days=1)
            
            if log_date == expected_date:
                streak += 1
                current_date = log_date
            else:
                break

        return streak

    def _check_if_new_record(self, user, mood_level):
        mood_logs = MoodLog.objects.filter(user=user, moodLevel=mood_level)
        return mood_logs.count() == 1

class MoodLogDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def put(self, request, mood_id):
        user = request.user
        try:
            mood_log = MoodLog.objects.get(id=mood_id, user=user)
        except MoodLog.DoesNotExist:
            return Response(
                {"error": "Mood entry not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        serializer = UpdateMoodLogSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        if 'moodLevel' in serializer.validated_data:
            mood_log.moodLevel = serializer.validated_data['moodLevel']
        if 'emotions' in serializer.validated_data:
            mood_log.emotions = serializer.validated_data['emotions']
        if 'notes' in serializer.validated_data:
            mood_log.notes = serializer.validated_data['notes']

        mood_log.save()

        return Response({
            "message": "Mood entry updated successfully"
        }, status=status.HTTP_200_OK)

    def delete(self, request, mood_id):
        user = request.user
        try:
            mood_log = MoodLog.objects.get(id=mood_id, user=user)
        except MoodLog.DoesNotExist:
            return Response(
                {"error": "Mood entry not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        mood_log.delete()

        return Response({
            "message": "Mood entry deleted"
        }, status=status.HTTP_200_OK)

class MoodStreakView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        mood_logs = MoodLog.objects.filter(user=user).order_by('-timestamp')

        if not mood_logs.exists():
            return Response({
                "message": "No mood logs found",
                "currentStreak": 0,
                "lastLogDate": None
            }, status=status.HTTP_200_OK)

        today = timezone.now().date()
        yesterday = today - timedelta(days=1)

        last_log_date = mood_logs.first().timestamp.date()
        
        if last_log_date == today:
            streak = 1
            current_date = today
        elif last_log_date == yesterday:
            streak = 1
            current_date = yesterday
        else:
            return Response({
                "message": "Streak calculated successfully",
                "currentStreak": 0,
                "lastLogDate": last_log_date.isoformat()
            }, status=status.HTTP_200_OK)

        for log in mood_logs[1:]:
            log_date = log.timestamp.date()
            expected_date = current_date - timedelta(days=1)
            
            if log_date == expected_date:
                streak += 1
                current_date = log_date
            else:
                break

        return Response({
            "message": "Streak calculated successfully",
            "currentStreak": streak,
            "lastLogDate": last_log_date.isoformat()
        }, status=status.HTTP_200_OK)
