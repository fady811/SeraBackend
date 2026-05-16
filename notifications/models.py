from django.db import models
from django.conf import settings

class NotificationSettings(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='notification_settings')
    dailyCheckIn = models.BooleanField(default=True)
    wellnessReminders = models.BooleanField(default=True)
    motivationalQuotes = models.BooleanField(default=True)
    chatFollowUps = models.BooleanField(default=True)
    
    class Meta:
        verbose_name = "Notification Setting"
        verbose_name_plural = "Notification Settings"

    def __str__(self):
        return f"Notifications for {self.user.email}"

class DeviceToken(models.Model):
    PLATFORM_CHOICES = [
        ('ios', 'iOS'),
        ('android', 'Android'),
    ]
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='device_tokens')
    token = models.CharField(max_length=255)
    platform = models.CharField(max_length=10, choices=PLATFORM_CHOICES)

    def __str__(self):
        return f"{self.platform} token for {self.user.email}"
