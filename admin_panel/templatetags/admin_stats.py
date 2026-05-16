from django import template
from django.utils import timezone
from datetime import timedelta
from django.db.models.functions import TruncDate
from django.db.models import Count
from django.contrib.auth import get_user_model
from chat.models import ChatSession, ChatMessage
from moods.models import MoodLog
import json

register = template.Library()
User = get_user_model()

@register.simple_tag
def get_admin_stats():
    total_users = User.objects.count()
    total_sessions = ChatSession.objects.count()
    total_messages = ChatMessage.objects.count()
    total_mood_logs = MoodLog.objects.count()
    
    # Premium stats (assuming isPremium field exists based on previous turns)
    premium_users = User.objects.filter(isPremium=True).count()
    free_users = total_users - premium_users

    # Last 30 days registration activity
    last_30_days = timezone.now() - timedelta(days=30)
    
    registrations_raw = User.objects.filter(date_joined__gte=last_30_days) \
        .annotate(date=TruncDate('date_joined')) \
        .values('date') \
        .annotate(count=Count('id')) \
        .order_by('date')
    
    # Last 30 days chat activity
    chat_activity_raw = ChatMessage.objects.filter(timestamp__gte=last_30_days) \
        .annotate(date=TruncDate('timestamp')) \
        .values('date') \
        .annotate(count=Count('id')) \
        .order_by('date')

    # Prepare labels and data for JS
    reg_labels = [r['date'].strftime('%b %d') for r in registrations_raw]
    reg_counts = [r['count'] for r in registrations_raw]
    
    chat_labels = [c['date'].strftime('%b %d') for c in chat_activity_raw]
    chat_counts = [c['count'] for c in chat_activity_raw]

    return {
        'total_users': total_users,
        'total_sessions': total_sessions,
        'total_messages': total_messages,
        'total_mood_logs': total_mood_logs,
        'premium_users': premium_users,
        'free_users': free_users,
        'reg_labels_json': json.dumps(reg_labels),
        'reg_counts_json': json.dumps(reg_counts),
        'chat_labels_json': json.dumps(chat_labels),
        'chat_counts_json': json.dumps(chat_counts),
    }
