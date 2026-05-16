import random
from datetime import timedelta
from django.core.management.base import BaseCommand
from django.utils import timezone
from django.contrib.auth import get_user_model
from chat.models import ChatSession, ChatMessage
from moods.models import MoodLog

User = get_user_model()

class Command(BaseCommand):
    help = 'Seeds fake analytics data for the past 30 days with correct backdating'

    def add_arguments(self, parser):
        parser.add_argument(
            '--clear',
            action='store_true',
            help='Clear existing data before seeding',
        )

    def handle(self, *args, **options):
        if options['clear']:
            self.stdout.write('Clearing existing data...')
            ChatMessage.objects.all().delete()
            ChatSession.objects.all().delete()
            MoodLog.objects.all().delete()
            User.objects.filter(is_staff=False).delete()
            self.stdout.write(self.style.SUCCESS('Successfully cleared data.'))

        self.stdout.write('Seeding new data for the past 30 days...')

        names = ["Ahmad Ali", "Sara Hassan", "John Doe", "Layla Kamel", "Omar Ziad", "Mona Fady", "Chris Evans", "Noura Sami"]
        emails = ["test{}@example.com", "user{}@sera.app", "demo{}@gmail.com", "member{}@outlook.com"]
        mood_notes = [
            "Feeling a bit overwhelmed today.",
            "Had a great session with Sera.",
            "Much better than yesterday.",
            "Still struggling with anxiety.",
            "Peaceful morning.",
            "Work was stressful.",
            "Found some peace in meditation."
        ]
        emotions_list = ["Happy", "Anxious", "Sad", "Calm", "Stressed", "Energetic", "Tired"]
        chat_contents = [
            "Hello, I need some help managing my stress.",
            "Hi Sera, can we talk about my day?",
            "I feel very anxious right now.",
            "What are some breathing exercises?",
            "I'm having trouble sleeping.",
            "Can you help me reframe my negative thoughts?",
            "I'm feeling much better now, thank you."
        ]
        sera_replies = [
            "I'm here for you. Let's take a deep breath together.",
            "Tell me more about what's on your mind.",
            "It's completely normal to feel this way. Let's look at some techniques.",
            "Try inhaling for 4 seconds, holding for 4, and exhaling for 4.",
            "Sleeping issues can be tough. Have you tried a digital detox before bed?",
            "Let's identify the evidence for and against that thought.",
            "I'm so glad to hear that! Keep up the great work."
        ]

        now = timezone.now()
        total_users = random.randint(60, 90)
        
        for i in range(total_users):
            # 1. Create User
            days_ago = random.randint(0, 30)
            reg_date = now - timedelta(days=days_ago, hours=random.randint(0, 23))
            
            name = random.choice(names)
            email = random.choice(emails).format(random.randint(1000, 99999))
            is_premium = random.random() < 0.25
            
            user = User.objects.create(
                email=email,
                name=name,
                isPremium=is_premium,
                status='active',
            )
            # FORCE BACKDATE date_joined (bypasses auto_now_add)
            User.objects.filter(pk=user.pk).update(date_joined=reg_date)
            
            # 2. Create Mood Logs
            num_moods = random.randint(2, 10)
            used_dates = set()
            for _ in range(num_moods):
                mood_days_ago = random.randint(0, (now - reg_date).days if (now - reg_date).days > 0 else 0)
                mood_date = now - timedelta(days=mood_days_ago, hours=random.randint(0, 23))
                
                if mood_date.date() in used_dates:
                    continue
                used_dates.add(mood_date.date())
                
                mood = MoodLog.objects.create(
                    user=user,
                    moodLevel=random.randint(0, 4),
                    emotions=random.sample(emotions_list, k=random.randint(1, 3)),
                    notes=random.choice(mood_notes),
                    date=mood_date.date()
                )
                # FORCE BACKDATE timestamp
                MoodLog.objects.filter(pk=mood.pk).update(timestamp=mood_date)

            # 3. Create Chat Sessions
            num_sessions = random.randint(1, 5)
            for _ in range(num_sessions):
                session_days_ago = random.randint(0, (now - reg_date).days if (now - reg_date).days > 0 else 0)
                session_date = now - timedelta(days=session_days_ago, hours=random.randint(0, 23))
                
                session = ChatSession.objects.create(
                    user=user,
                    preview=random.choice(chat_contents)[:50]
                )
                # FORCE BACKDATE createdAt
                ChatSession.objects.filter(pk=session.pk).update(createdAt=session_date)

                # 4. Create Messages
                num_msgs = random.randint(3, 12)
                msg_time = session_date
                for j in range(num_msgs):
                    role = 'user' if j % 2 == 0 else 'sera'
                    content = random.choice(chat_contents) if role == 'user' else random.choice(sera_replies)
                    
                    msg_time += timedelta(minutes=random.randint(1, 5))
                    
                    msg = ChatMessage.objects.create(
                        session=session,
                        role=role,
                        content=content,
                        emotionDetected=random.choice(emotions_list) if role == 'user' else ""
                    )
                    # FORCE BACKDATE timestamp
                    ChatMessage.objects.filter(pk=msg.pk).update(timestamp=msg_time)

        self.stdout.write(self.style.SUCCESS(f'Successfully seeded {total_users} users and their activity with correct backdating.'))
