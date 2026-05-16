from django.contrib import admin
from .models import MoodLog

@admin.register(MoodLog)
class MoodLogAdmin(admin.ModelAdmin):
    list_display = ('user', 'moodLevel', 'timestamp')
    list_filter = ('moodLevel', 'timestamp')
    search_fields = ('user__email', 'notes')
