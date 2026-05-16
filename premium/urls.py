from django.urls import path
from .views import PremiumStatusView, SubscribeView, CancelSubscriptionView

urlpatterns = [
    path('status', PremiumStatusView.as_view(), name='premium-status'),
    path('subscribe', SubscribeView.as_view(), name='premium-subscribe'),
    path('cancel', CancelSubscriptionView.as_view(), name='premium-cancel'),
]
