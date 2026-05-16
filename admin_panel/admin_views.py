from django.shortcuts import render
from django.contrib.admin.views.decorators import staff_member_required
from django.contrib import admin
from django.utils import timezone
from datetime import timedelta
from django.db.models.functions import TruncDate
from django.db.models import Count
from django.contrib.auth import get_user_model
from chat.models import ChatSession, ChatMessage
from moods.models import MoodLog
import json

User = get_user_model()

@staff_member_required
def admin_dashboard_view(request):
    # Standard Admin Context (Required for Jazzmin Sidebar)
    context = admin.site.each_context(request)
    context.update({
        'app_list': admin.site.get_app_list(request),
    })

    # Basic Stats
    total_users = User.objects.count()
    total_sessions = ChatSession.objects.count()
    total_messages = ChatMessage.objects.count()
    total_mood_logs = MoodLog.objects.count()
    
    # Premium Stats
    premium_users = User.objects.filter(isPremium=True).count()
    free_users = total_users - premium_users

    # Time-based Queries (Last 30 Days)
    last_30_days = timezone.now() - timedelta(days=30)
    
    # Registration Activity
    registrations_raw = User.objects.filter(date_joined__gte=last_30_days) \
        .annotate(date=TruncDate('date_joined')) \
        .values('date') \
        .annotate(count=Count('id')) \
        .order_by('date')
    
    # Chat Activity
    chat_activity_raw = ChatMessage.objects.filter(timestamp__gte=last_30_days) \
        .annotate(date=TruncDate('timestamp')) \
        .values('date') \
        .annotate(count=Count('id')) \
        .order_by('date')

    # Formatting data for Chart.js
    reg_labels = [r['date'].strftime('%b %d') for r in registrations_raw]
    reg_counts = [r['count'] for r in registrations_raw]
    
    chat_labels = [c['date'].strftime('%b %d') for c in chat_activity_raw]
    chat_counts = [c['count'] for c in chat_activity_raw]

    context.update({
        'title': 'Analytics Dashboard',
        
        # Custom Stats
        'total_users': total_users,
        'total_sessions': total_sessions,
        'total_messages': total_messages,
        'total_mood_logs': total_mood_logs,
        'premium_users': premium_users,
        'free_users': free_users,
        
        # Chart Data
        'reg_labels': json.dumps(reg_labels),
        'reg_counts': json.dumps(reg_counts),
        'chat_labels': json.dumps(chat_labels),
        'chat_counts': json.dumps(chat_counts),
    })
    
    return render(request, 'admin/index.html', context)
