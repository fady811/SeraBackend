from rest_framework import serializers
from .models import ChatSession, ChatMessage

class ChatMessageSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatMessage
        fields = ('id', 'role', 'content', 'emotionDetected', 'timestamp')
        read_only_fields = ('id', 'timestamp')

class ChatSessionSerializer(serializers.ModelSerializer):
    class Meta:
        model = ChatSession
        fields = ('id', 'createdAt', 'preview')
        read_only_fields = ('id', 'createdAt')

class SendMessageSerializer(serializers.Serializer):
    sessionId = serializers.IntegerField(required=False, allow_null=True)
    message = serializers.CharField(required=True, max_length=5000)
    conversationHistory = serializers.ListField(
        child=serializers.DictField(),
        required=False,
        allow_empty=True
    )

class VoiceMessageSerializer(serializers.Serializer):
    audio_file = serializers.FileField(required=True)

class ChatLimitSerializer(serializers.Serializer):
    remainingMessages = serializers.IntegerField()
    totalLimit = serializers.IntegerField()
    resetDate = serializers.DateTimeField()
