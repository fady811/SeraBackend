from rest_framework import serializers
from django.contrib.auth import get_user_model
from .models import MoodLog

User = get_user_model()

class MoodLogSerializer(serializers.ModelSerializer):
    class Meta:
        model = MoodLog
        fields = ('id', 'moodLevel', 'emotions', 'notes', 'timestamp')
        read_only_fields = ('id', 'timestamp')

class CreateMoodLogSerializer(serializers.Serializer):
    moodLevel = serializers.IntegerField(min_value=0, max_value=4)
    emotions = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_empty=True
    )
    notes = serializers.CharField(required=False, allow_blank=True)
    timestamp = serializers.DateTimeField(required=False)

class UpdateMoodLogSerializer(serializers.Serializer):
    moodLevel = serializers.IntegerField(min_value=0, max_value=4, required=False)
    emotions = serializers.ListField(
        child=serializers.CharField(),
        required=False,
        allow_empty=True
    )
    notes = serializers.CharField(required=False, allow_blank=True)
