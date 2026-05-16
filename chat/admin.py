from django.contrib import admin
from .models import ChatSession, ChatMessage

class ChatMessageInline(admin.TabularInline):
    model = ChatMessage
    extra = 0

@admin.register(ChatSession)
class ChatSessionAdmin(admin.ModelAdmin):
    list_display = ('id', 'user', 'createdAt', 'preview')
    list_filter = ('createdAt',)
    search_fields = ('user__email', 'preview')
    inlines = [ChatMessageInline]

@admin.register(ChatMessage)
class ChatMessageAdmin(admin.ModelAdmin):
    list_display = ('session', 'role', 'emotionDetected', 'timestamp')
    list_filter = ('role', 'timestamp', 'emotionDetected')
    search_fields = ('content', 'emotionDetected')
    readonly_fields = ('content', 'emotionDetected', 'timestamp', 'role', 'session')
