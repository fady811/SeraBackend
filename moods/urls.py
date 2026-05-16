from django.urls import path
from .views import MoodLogView, MoodLogDetailView, MoodStreakView

urlpatterns = [
    path('', MoodLogView.as_view(), name='mood-log'),
    path('<int:mood_id>/', MoodLogDetailView.as_view(), name='mood-log-detail'),
    path('streak/', MoodStreakView.as_view(), name='mood-streak'),
]
