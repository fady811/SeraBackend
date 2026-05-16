from django.core.management.base import BaseCommand
from recommendations.models import Recommendation

class Command(BaseCommand):
    help = 'Seed recommendations data (activities and articles)'

    def handle(self, *args, **kwargs):
        activities = [
            {"title": "Deep Breathing Exercise", "type": "activity", "isPremium": False, "content": "Take 5 deep breaths, inhaling for 4 seconds, holding for 7 seconds, and exhaling for 8 seconds.", "relatedMoodLevel": 0},
            {"title": "5-Minute Meditation", "type": "activity", "isPremium": False, "content": "Sit comfortably, close your eyes, and focus on your breath for 5 minutes.", "relatedMoodLevel": 0},
            {"title": "Journaling", "type": "activity", "isPremium": False, "content": "Write down your thoughts and feelings for 10 minutes.", "relatedMoodLevel": 0},
            {"title": "Walk Outside", "type": "activity", "isPremium": False, "content": "Take a 15-minute walk outside to get fresh air and sunlight.", "relatedMoodLevel": 1},
            {"title": "Listen to Calming Music", "type": "activity", "isPremium": False, "content": "Listen to your favorite calming music playlist for 20 minutes.", "relatedMoodLevel": 1},
            {"title": "Progressive Muscle Relaxation", "type": "activity", "isPremium": True, "content": "Tense and relax each muscle group from your toes to your head.", "relatedMoodLevel": 1},
            {"title": "Gratitude Practice", "type": "activity", "isPremium": False, "content": "Write down 3 things you're grateful for today.", "relatedMoodLevel": 2},
            {"title": "Stretching", "type": "activity", "isPremium": False, "content": "Do a 10-minute full body stretching routine.", "relatedMoodLevel": 2},
            {"title": "Call a Friend", "type": "activity", "isPremium": False, "content": "Reach out to a friend or family member for a chat.", "relatedMoodLevel": 2},
            {"title": "Creative Expression", "type": "activity", "isPremium": True, "content": "Draw, paint, or write something creative for 30 minutes.", "relatedMoodLevel": 2},
            {"title": "Exercise", "type": "activity", "isPremium": False, "content": "Do a 20-minute workout or physical activity you enjoy.", "relatedMoodLevel": 3},
            {"title": "Mindful Eating", "type": "activity", "isPremium": True, "content": "Eat a meal slowly, paying attention to flavors and textures.", "relatedMoodLevel": 3},
            {"title": "Nature Walk", "type": "activity", "isPremium": False, "content": "Spend 30 minutes in nature, observing your surroundings.", "relatedMoodLevel": 3},
            {"title": "Social Activity", "type": "activity", "isPremium": False, "content": "Plan a social activity with friends or family.", "relatedMoodLevel": 4},
            {"title": "Celebrate Achievement", "type": "activity", "isPremium": True, "content": "Take time to acknowledge and celebrate a recent achievement.", "relatedMoodLevel": 4},
        ]

        articles = [
            {"title": "How to Manage Anxiety", "type": "article", "isPremium": False, "content": "Learn practical techniques for managing anxiety in daily life.", "relatedMoodLevel": 0},
            {"title": "Benefits of Daily Mood Tracking", "type": "article", "isPremium": False, "content": "Discover how tracking your mood can improve emotional awareness.", "relatedMoodLevel": 1},
            {"title": "Understanding Your Emotions", "type": "article", "isPremium": True, "content": "A deep dive into emotional intelligence and self-awareness.", "relatedMoodLevel": 1},
            {"title": "Building Resilience", "type": "article", "isPremium": False, "content": "Tips and strategies for building mental resilience.", "relatedMoodLevel": 2},
            {"title": "The Power of Mindfulness", "type": "article", "isPremium": True, "content": "How mindfulness practice can transform your mental wellbeing.", "relatedMoodLevel": 2},
            {"title": "Healthy Habits for Mental Health", "type": "article", "isPremium": False, "content": "Simple daily habits that support mental wellness.", "relatedMoodLevel": 3},
            {"title": "Stress Management Techniques", "type": "article", "isPremium": False, "content": "Effective ways to manage and reduce stress.", "relatedMoodLevel": 3},
            {"title": "Finding Balance in Life", "type": "article", "isPremium": True, "content": "Strategies for achieving work-life balance.", "relatedMoodLevel": 4},
            {"title": "Positive Psychology", "type": "article", "isPremium": False, "content": "The science of happiness and positive thinking.", "relatedMoodLevel": 4},
            {"title": "Maintaining Mental Wellness", "type": "article", "isPremium": True, "content": "Long-term strategies for maintaining optimal mental health.", "relatedMoodLevel": 4},
        ]

        created_count = 0

        for activity in activities:
            Recommendation.objects.get_or_create(
                title=activity["title"],
                defaults={
                    "type": activity["type"],
                    "isPremium": activity["isPremium"],
                    "content": activity["content"],
                    "relatedMoodLevel": activity["relatedMoodLevel"]
                }
            )
            created_count += 1

        for article in articles:
            Recommendation.objects.get_or_create(
                title=article["title"],
                defaults={
                    "type": article["type"],
                    "isPremium": article["isPremium"],
                    "content": article["content"],
                    "relatedMoodLevel": article["relatedMoodLevel"]
                }
            )
            created_count += 1

        self.stdout.write(
            self.style.SUCCESS(f'Successfully seeded {created_count} recommendations')
        )
