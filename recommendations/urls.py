from django.urls import path
from .views import RecommendationsView, ActivityCompleteView

urlpatterns = [
    path('', RecommendationsView.as_view(), name='recommendations'),
    path('activities/<int:activity_id>/complete/', ActivityCompleteView.as_view(), name='activity-complete'),
]
