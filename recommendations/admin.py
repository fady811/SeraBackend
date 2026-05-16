from django.contrib import admin
from .models import Recommendation, UserActivity

@admin.register(Recommendation)
class RecommendationAdmin(admin.ModelAdmin):
    list_display = ('title', 'type', 'isPremium', 'relatedMoodLevel')
    list_filter = ('type', 'isPremium', 'relatedMoodLevel')
    search_fields = ('title', 'content')

@admin.register(UserActivity)
class UserActivityAdmin(admin.ModelAdmin):
    list_display = ('user', 'recommendation', 'completedAt')
    list_filter = ('completedAt',)
    search_fields = ('user__email', 'recommendation__title')
