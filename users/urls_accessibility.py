from django.urls import path
from .views_accessibility import AccessibilitySettingsView

urlpatterns = [
    path('settings', AccessibilitySettingsView.as_view(), name='accessibility-settings'),
]
