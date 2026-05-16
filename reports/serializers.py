from rest_framework import serializers

class ReportSerializer(serializers.Serializer):
    averageMood = serializers.FloatField()
    trendDirection = serializers.CharField()
    moodChartData = serializers.ListField()
    topEmotions = serializers.ListField()
    insights = serializers.ListField()
