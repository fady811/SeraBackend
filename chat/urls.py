from django.urls import path
from .views import (
    SendMessageView, VoiceMessageView, ChatSessionsView,
    ChatSessionDetailView, ChatLimitView
)

urlpatterns = [
    path('message/', SendMessageView.as_view(), name='send-message'),
    path('voice/', VoiceMessageView.as_view(), name='voice-message'),
    path('sessions/', ChatSessionsView.as_view(), name='chat-sessions'),
    path('sessions/<int:session_id>/', ChatSessionDetailView.as_view(), name='chat-session-detail'),
    path('limit/', ChatLimitView.as_view(), name='chat-limit'),
]
