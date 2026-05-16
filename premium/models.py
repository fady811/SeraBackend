from django.db import models
from django.conf import settings

class PremiumSubscription(models.Model):
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name='premium_subscription')
    plan = models.CharField(max_length=50)
    startDate = models.DateTimeField(auto_now_add=True)
    expiresAt = models.DateTimeField()
    isActive = models.BooleanField(default=True)
    trialActive = models.BooleanField(default=False)
    
    class Meta:
        verbose_name = "Premium Subscription"
        verbose_name_plural = "Premium Subscriptions"

    def __str__(self):
        return f"{self.plan} for {self.user.email}"
