from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Q
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import ChatSession, ChatMessage
from .serializers import (
    SendMessageSerializer, VoiceMessageSerializer,
    ChatSessionSerializer, ChatMessageSerializer, ChatLimitSerializer
)
from .services import groq_client, SERA_SYSTEM_PROMPT

FREE_USER_MESSAGE_LIMIT = 20

class SendMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = SendMessageSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        user = request.user
        session_id = serializer.validated_data.get('sessionId')
        message = serializer.validated_data['message']
        conversation_history = serializer.validated_data.get('conversationHistory', [])

        try:
            if not user.isPremium:
                today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
                messages_today = ChatMessage.objects.filter(
                    session__user=user,
                    role='user',
                    timestamp__gte=today_start
                ).count()

                if messages_today >= FREE_USER_MESSAGE_LIMIT:
                    return Response(
                        {"error": "Daily message limit reached. Upgrade to premium for unlimited access."},
                        status=status.HTTP_403_FORBIDDEN
                    )

            if session_id:
                try:
                    session = ChatSession.objects.get(id=session_id, user=user)
                except ChatSession.DoesNotExist:
                    return Response(
                        {"error": "Invalid session ID"},
                        status=status.HTTP_404_NOT_FOUND
                    )
            else:
                session = ChatSession.objects.create(
                    user=user,
                    preview=message[:100]
                )

            user_message = ChatMessage.objects.create(
                session=session,
                role='user',
                content=message,
                emotionDetected=groq_client.detect_emotion(message)
            )

            messages = [{"role": "system", "content": SERA_SYSTEM_PROMPT}]
            
            if conversation_history:
                messages.extend(conversation_history)
            
            messages.append({"role": "user", "content": message})

            reply = groq_client.chat_completion(messages)

            sera_message = ChatMessage.objects.create(
                session=session,
                role='sera',
                content=reply,
                emotionDetected=groq_client.detect_emotion(reply)
            )

            return Response({
                "message": "Message sent successfully",
                "messageId": str(sera_message.id),
                "reply": reply,
                "emotionDetected": sera_message.emotionDetected,
                "timestamp": sera_message.timestamp.isoformat(),
                "sessionId": str(session.id)
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"AI service unavailable: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class VoiceMessageView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        serializer = VoiceMessageSerializer(data=request.data)
        if not serializer.is_valid():
            return Response(serializer.errors, status=status.HTTP_400_BAD_REQUEST)

        audio_file = serializer.validated_data['audio_file']
        print(f"[VoiceMessageView] Received file: {audio_file.name}, size: {audio_file.size}, type: {audio_file.content_type}")

        try:
            # Use Groq Whisper API for transcription
            transcribed_text = groq_client.transcribe_audio(audio_file)

            return Response({
                "message": "Audio transcribed successfully",
                "text": transcribed_text
            }, status=status.HTTP_200_OK)

        except Exception as e:
            return Response(
                {"error": f"Voice processing failed: {str(e)}"},
                status=status.HTTP_500_INTERNAL_SERVER_ERROR
            )

class ChatSessionsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        sessions = ChatSession.objects.filter(user=user).order_by('-createdAt')

        session_data = []
        for session in sessions:
            session_data.append({
                "sessionId": str(session.id),
                "preview": session.preview,
                "date": session.createdAt.isoformat()
            })

        return Response({
            "message": "Sessions retrieved successfully",
            "sessions": session_data
        }, status=status.HTTP_200_OK)

class ChatSessionDetailView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request, session_id):
        user = request.user
        try:
            session = ChatSession.objects.get(id=session_id, user=user)
        except ChatSession.DoesNotExist:
            return Response(
                {"error": "Session not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        messages = ChatMessage.objects.filter(session=session).order_by('timestamp')
        message_data = []
        for msg in messages:
            message_data.append({
                "role": msg.role,
                "content": msg.content,
                "emotionDetected": msg.emotionDetected,
                "timestamp": msg.timestamp.isoformat()
            })

        return Response({
            "message": "Session retrieved successfully",
            "sessionId": str(session.id),
            "messages": message_data
        }, status=status.HTTP_200_OK)

    def delete(self, request, session_id):
        user = request.user
        try:
            session = ChatSession.objects.get(id=session_id, user=user)
        except ChatSession.DoesNotExist:
            return Response(
                {"error": "Session not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        session.delete()

        return Response({
            "message": "Session deleted successfully"
        }, status=status.HTTP_200_OK)

class ChatLimitView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        if user.isPremium:
            return Response({
                "message": "Premium user has unlimited messages",
                "remainingMessages": -1,
                "totalLimit": -1,
                "resetDate": None,
                "isPremium": True
            }, status=status.HTTP_200_OK)

        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)
        messages_today = ChatMessage.objects.filter(
            session__user=user,
            role='user',
            timestamp__gte=today_start
        ).count()

        remaining = max(0, FREE_USER_MESSAGE_LIMIT - messages_today)
        reset_date = (today_start + timedelta(days=1)).isoformat()

        return Response({
            "message": "Message limit retrieved successfully",
            "remainingMessages": remaining,
            "totalLimit": FREE_USER_MESSAGE_LIMIT,
            "resetDate": reset_date,
            "isPremium": False
        }, status=status.HTTP_200_OK)
