from django.db import models
from django.conf import settings
from django.utils import timezone

class MoodLog(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='mood_logs')
    moodLevel = models.IntegerField()  # 0-4
    emotions = models.JSONField()  # Store list of emotions
    notes = models.TextField(blank=True)
    timestamp = models.DateTimeField(auto_now_add=True)
    date = models.DateField(default=timezone.now)

    class Meta:
        verbose_name = "Mood Log"
        verbose_name_plural = "Mood Logs"
        constraints = [
            models.UniqueConstraint(fields=['user', 'date'], name='unique_user_mood_day')
        ]

    def __str__(self):
        return f"{self.user.email} - {self.moodLevel} at {self.date}"
