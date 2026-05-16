from django.contrib import admin
from .models import AIModelConfig, BackupLog

@admin.register(AIModelConfig)
class AIModelConfigAdmin(admin.ModelAdmin):
    list_display = ('modelName', 'temperature', 'updatedAt')
    list_filter = ('updatedAt',)
    search_fields = ('modelName',)

@admin.register(BackupLog)
class BackupLogAdmin(admin.ModelAdmin):
    list_display = ('date', 'status', 'size')
    list_filter = ('status', 'date')
    readonly_fields = ('date', 'status', 'size')
