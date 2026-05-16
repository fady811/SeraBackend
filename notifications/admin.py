from django.contrib import admin
from .models import NotificationSettings, DeviceToken

@admin.register(NotificationSettings)
class NotificationSettingsAdmin(admin.ModelAdmin):
    list_display = ('user', 'dailyCheckIn', 'wellnessReminders', 'motivationalQuotes', 'chatFollowUps')

@admin.register(DeviceToken)
class DeviceTokenAdmin(admin.ModelAdmin):
    list_display = ('user', 'platform', 'token')
    list_filter = ('platform',)
    search_fields = ('user__email', 'token')
