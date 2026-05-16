from django.urls import path
from .views import NotificationSettingsView, RegisterDeviceView

urlpatterns = [
    path('settings', NotificationSettingsView.as_view(), name='notification-settings'),
    path('register-device', RegisterDeviceView.as_view(), name='register-device'),
]
