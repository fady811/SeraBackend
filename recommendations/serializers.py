from rest_framework import serializers
from django.utils import timezone
from .models import Recommendation, UserActivity

class RecommendationSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recommendation
        fields = ('id', 'title', 'type', 'isPremium', 'content', 'relatedMoodLevel')

class ActivitySerializer(serializers.ModelSerializer):
    completed = serializers.SerializerMethodField()

    class Meta:
        model = Recommendation
        fields = ('id', 'title', 'category', 'duration', 'isPremium', 'content', 'completed')

    def get_completed(self, obj):
        request = self.context.get('request')
        if request and request.user.is_authenticated:
            today_start = timezone.now().date()
            return UserActivity.objects.filter(
                user=request.user,
                recommendation=obj,
                completedAt__date=today_start
            ).exists()
        return False

class ArticleSerializer(serializers.ModelSerializer):
    class Meta:
        model = Recommendation
        fields = ('id', 'title', 'category', 'duration', 'isPremium', 'content')
