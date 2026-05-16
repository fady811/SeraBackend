from django.contrib import admin
from .models import PremiumSubscription

@admin.register(PremiumSubscription)
class PremiumSubscriptionAdmin(admin.ModelAdmin):
    list_display = ('user', 'plan', 'startDate', 'expiresAt', 'isActive')
    list_filter = ('plan', 'isActive')
    search_fields = ('user__email',)
