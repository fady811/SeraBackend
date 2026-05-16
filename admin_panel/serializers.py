from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import AIModelConfig, BackupLog
from moods.models import MoodLog
from chat.models import ChatSession

User = get_user_model()

class UserListSerializer(serializers.ModelSerializer):
    class Meta:
        model = User
        fields = ('id', 'email', 'isPremium', 'status', 'date_joined')

class UserDetailSerializer(serializers.ModelSerializer):
    stats = serializers.SerializerMethodField()

    class Meta:
        model = User
        fields = ('id', 'name', 'email', 'isPremium', 'status', 'date_joined', 'stats')

    def get_stats(self, obj):
        total_mood_logs = MoodLog.objects.filter(user=obj).count()
        total_chat_sessions = ChatSession.objects.filter(user=obj).count()
        return {
            'totalMoodLogs': total_mood_logs,
            'totalChatSessions': total_chat_sessions,
            'joinedAt': obj.date_joined.isoformat() if hasattr(obj, 'date_joined') else None
        }

class UpdateUserStatusSerializer(serializers.Serializer):
    status = serializers.ChoiceField(choices=['active', 'banned', 'flagged'])
    reason = serializers.CharField(required=False, allow_blank=True)

class AIModelConfigSerializer(serializers.ModelSerializer):
    class Meta:
        model = AIModelConfig
        fields = ('modelName', 'temperature', 'systemPrompt')

class BackupLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = BackupLog
        fields = ('id', 'date', 'status', 'size')
