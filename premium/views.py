from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from django.utils import timezone
from datetime import timedelta
from .models import PremiumSubscription
from users.models import User

class PremiumStatusView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        
        # Ensure user.isPremium correctly reflects active subscription
        subscription = PremiumSubscription.objects.filter(user=user, isActive=True, expiresAt__gt=timezone.now()).first()
        
        if subscription:
            if not user.isPremium:
                user.isPremium = True
                user.save()
                
            return Response({
                "isPremium": True,
                "plan": subscription.plan,
                "expiresAt": subscription.expiresAt,
                "trialActive": subscription.trialActive
            }, status=status.HTTP_200_OK)
            
        else:
            if user.isPremium:
                user.isPremium = False
                user.save()
                
            return Response({
                "isPremium": False,
                "plan": "free",
                "expiresAt": None,
                "trialActive": False
            }, status=status.HTTP_200_OK)

class SubscribeView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        plan_id = request.data.get('planId', 'monthly')
        
        # TODO: Replace with real Stripe checkout in production
        # Simulating successful subscription
        
        # Calculate expiry
        if plan_id == 'yearly':
            expires_at = timezone.now() + timedelta(days=365)
            plan_name = 'Yearly Premium'
        else:
            expires_at = timezone.now() + timedelta(days=30)
            plan_name = 'Monthly Premium'
            
        # Delete any existing subscriptions to ensure a clean state
        PremiumSubscription.objects.filter(user=user).delete()
        
        # Create new subscription
        subscription = PremiumSubscription.objects.create(
            user=user,
            plan=plan_name,
            expiresAt=expires_at,
            isActive=True,
            trialActive=False
        )
        
        # Update user
        user.isPremium = True
        user.save()
        
        return Response({
            "message": "Successfully subscribed to Premium",
            "isPremium": True,
            "plan": subscription.plan,
            "expiresAt": subscription.expiresAt
        }, status=status.HTTP_200_OK)

class CancelSubscriptionView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request):
        user = request.user
        reason = request.data.get('reason', '')
        
        # Find any active or inactive subscriptions for this user
        subscriptions = PremiumSubscription.objects.filter(user=user)
        
        if subscriptions.exists():
            # Delete the records from database
            subscriptions.delete()
            
            # Reset user premium status
            user.isPremium = False
            user.save()
            
            return Response({
                "message": "Subscription deleted from database successfully",
                "isPremium": False
            }, status=status.HTTP_200_OK)
            
        return Response({
            "error": "No subscription found to delete"
        }, status=status.HTTP_400_BAD_REQUEST)

