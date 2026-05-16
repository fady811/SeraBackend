from django.db import models
from django.conf import settings

class Recommendation(models.Model):
    title = models.CharField(max_length=255)
    type = models.CharField(max_length=50)  # activity, article
    category = models.CharField(max_length=100, default='wellness')
    duration = models.IntegerField(default=5)  # minutes
    isPremium = models.BooleanField(default=False)
    content = models.TextField()
    relatedMoodLevel = models.IntegerField(null=True, blank=True)

    class Meta:
        verbose_name = "Recommendation"
        verbose_name_plural = "Recommendations"

    def __str__(self):
        return self.title

class UserActivity(models.Model):
    user = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='activities')
    recommendation = models.ForeignKey(Recommendation, on_delete=models.CASCADE)
    completedAt = models.DateTimeField(auto_now_add=True)

    class Meta:
        verbose_name = "User Activity"
        verbose_name_plural = "User Activities"

    def __str__(self):
        return f"{self.user.email} completed {self.recommendation.title}"
