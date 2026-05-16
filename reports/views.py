from datetime import datetime, timedelta
from django.utils import timezone
from django.db.models import Avg, Count
from rest_framework import status
from rest_framework.response import Response
from rest_framework.views import APIView
from rest_framework.permissions import IsAuthenticated
from moods.models import MoodLog
from chat.models import ChatMessage

class ReportsView(APIView):
    permission_classes = [IsAuthenticated]

    def get(self, request):
        user = request.user
        period = request.query_params.get('period', 'weekly')

        if period not in ['daily', 'weekly', 'monthly']:
            period = 'weekly'

        today = timezone.now().date()
        
        if period == 'daily':
            start_date = today
            previous_start_date = today - timedelta(days=1)
            previous_end_date = today - timedelta(days=1)
        elif period == 'weekly':
            start_date = today - timedelta(days=7)
            previous_start_date = start_date - timedelta(days=7)
            previous_end_date = start_date
        else:
            start_date = today - timedelta(days=30)
            previous_start_date = start_date - timedelta(days=30)
            previous_end_date = start_date

        mood_logs = MoodLog.objects.filter(
            user=user,
            date__gte=start_date
        ).order_by('date')

        if not mood_logs.exists():
            return Response(
                {"error": "Not enough data to generate report"},
                status=status.HTTP_404_NOT_FOUND
            )

        average_mood = mood_logs.aggregate(Avg('moodLevel'))['moodLevel__avg']
        average_mood = round(average_mood, 1) if average_mood else 0

        previous_mood_logs = MoodLog.objects.filter(
            user=user,
            date__gte=previous_start_date,
            date__lte=previous_end_date
        )

        previous_average = previous_mood_logs.aggregate(Avg('moodLevel'))['moodLevel__avg']
        previous_average = round(previous_average, 1) if previous_average else 0

        # Calculate trend percentage
        if previous_average > 0:
            trend_value = round(((average_mood - previous_average) / previous_average) * 100, 1)
        else:
            trend_value = 0

        if average_mood > previous_average:
            trend_direction = 'up'
        elif average_mood < previous_average:
            trend_direction = 'down'
        else:
            trend_direction = 'stable'

        # Chat Sessions Count
        chat_sessions = ChatMessage.objects.filter(
            session__user=user,
            timestamp__date__gte=start_date
        ).values('session').distinct().count()

        mood_chart_data = []
        for log in mood_logs:
            mood_chart_data.append({
                "date": log.date.isoformat(),
                "score": log.moodLevel,
                "label": log.date.strftime('%a') if period == 'weekly' else log.date.strftime('%d %b')
            })

        all_emotions = []
        for log in mood_logs:
            if log.emotions:
                all_emotions.extend(log.emotions)

        emotion_counts = {}
        for emotion in all_emotions:
            emotion_counts[emotion] = emotion_counts.get(emotion, 0) + 1

        sorted_emotions = sorted(emotion_counts.items(), key=lambda x: x[1], reverse=True)
        top_emotions = [
            {"emotion": emotion[0], "count": emotion[1]} 
            for emotion in sorted_emotions[:5]
        ]

        insights = self._generate_insights(trend_direction, average_mood, chat_sessions)

        return Response({
            "message": "Report generated successfully",
            "data": {
                "averageMood": average_mood,
                "trendDirection": trend_direction,
                "trendValue": trend_value,
                "chatSessions": chat_sessions,
                "moodLogsCount": mood_logs.count(),
                "moodChartData": mood_chart_data,
                "topEmotions": top_emotions,
                "insights": insights
            }
        }, status=status.HTTP_200_OK)

    def _generate_insights(self, trend_direction, average_mood, chat_sessions):
        insights = []

        if trend_direction == 'up':
            insights.append({
                "id": "mood_improved",
                "icon": "📈",
                "titleKey": "moodImproved",
                "descKey": "moodImprovedDesc"
            })
        elif trend_direction == 'down':
            insights.append({
                "id": "mood_declined",
                "icon": "📉",
                "titleKey": "moodDeclined",
                "descKey": "moodDeclinedDesc"
            })

        if chat_sessions > 3:
            insights.append({
                "id": "active_chatting",
                "icon": "💬",
                "titleKey": "feelBetterChatting",
                "descKey": "feelBetterChattingDesc"
            })

        if average_mood >= 3:
            insights.append({
                "id": "positive_overall",
                "icon": "✨",
                "titleKey": "positiveOverall",
                "descKey": "positiveOverallDesc"
            })

        # Add a default insight if none generated
        if not insights:
            insights.append({
                "id": "consistency",
                "icon": "📅",
                "titleKey": "consistencyIsKey",
                "descKey": "consistencyDesc"
            })

        return insights
