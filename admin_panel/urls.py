from django.urls import path
from .views import (
    UsersListView, UserDetailView, UserStatusUpdateView,
    AnalyticsDashboardView, ExportReportsView, AIModelUpdateView, BackupsView
)

urlpatterns = [
    path('users', UsersListView.as_view(), name='admin-users'),
    path('users/<int:user_id>', UserDetailView.as_view(), name='admin-user-detail'),
    path('users/<int:user_id>/status', UserStatusUpdateView.as_view(), name='admin-user-status'),
    path('analytics/dashboard', AnalyticsDashboardView.as_view(), name='admin-analytics'),
    path('reports/export', ExportReportsView.as_view(), name='admin-export'),
    path('ai-model/update', AIModelUpdateView.as_view(), name='admin-ai-model'),
    path('backups', BackupsView.as_view(), name='admin-backups'),
]
