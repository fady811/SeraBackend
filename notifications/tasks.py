from celery import shared_task
from django.utils import timezone
from .models import NotificationSettings

@shared_task
def send_daily_check_in_reminder():
    users_with_daily_checkin = NotificationSettings.objects.filter(dailyCheckIn=True)
    
    for settings in users_with_daily_checkin:
        user = settings.user
        print(f"Daily check-in reminder sent to: {user.email}")
    
    return f"Sent daily check-in reminders to {users_with_daily_checkin.count()} users"
