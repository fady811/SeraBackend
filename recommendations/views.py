from datetime import datetime, timedelta
from django.utils import timezone
import random
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from .models import Recommendation, UserActivity
from .serializers import ActivitySerializer, ArticleSerializer

class RecommendationsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user

        latest_mood_log = user.mood_logs.order_by('-timestamp').first()

        if latest_mood_log:
            mood_level = latest_mood_log.moodLevel
        else:
            mood_level = 2

        recommendations = Recommendation.objects.filter(relatedMoodLevel=mood_level)

        activities = recommendations.filter(type='activity')
        articles = recommendations.filter(type='article')

        if not activities.exists():
            activities = Recommendation.objects.filter(type='activity')
        if not articles.exists():
            articles = Recommendation.objects.filter(type='article')

        activities_list = []
        for activity in activities:
            serializer = ActivitySerializer(activity, context={'request': request})
            activities_list.append(serializer.data)

        articles_list = []
        for article in articles:
            serializer = ArticleSerializer(article)
            articles_list.append(serializer.data)

        if activities_list:
            daily_recommendation = random.choice(activities_list)
        else:
            daily_recommendation = None

        return Response({
            "message": "Recommendations retrieved successfully",
            "data": {
                "dailyRecommendation": daily_recommendation,
                "activities": activities_list,
                "articles": articles_list
            }
        }, status=status.HTTP_200_OK)

class ActivityCompleteView(APIView):
    permission_classes = [IsAuthenticated]

    def post(self, request, activity_id):
        user = request.user

        try:
            activity = Recommendation.objects.get(id=activity_id, type='activity')
        except Recommendation.DoesNotExist:
            return Response(
                {"error": "Activity not found"},
                status=status.HTTP_404_NOT_FOUND
            )

        today_start = timezone.now().replace(hour=0, minute=0, second=0, microsecond=0)

        existing_completion = UserActivity.objects.filter(
            user=user,
            recommendation=activity,
            completedAt__gte=today_start
        ).first()

        if existing_completion:
            return Response({
                "message": "Already completed today"
            }, status=status.HTTP_200_OK)

        UserActivity.objects.create(
            user=user,
            recommendation=activity
        )

        return Response({
            "message": "Activity marked as complete"
        }, status=status.HTTP_200_OK)
