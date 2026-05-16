from django.db import models

class AIModelConfig(models.Model):
    modelName = models.CharField(max_length=255, default='llama-3.3-70b-versatile')
    temperature = models.FloatField(default=0.7)
    systemPrompt = models.TextField(default='You are SERA (Supportive Emotional Response Assistant), an empathetic mental health assistant.')
    updatedAt = models.DateTimeField(auto_now=True)

    class Meta:
        verbose_name = "AI Model Configuration"
        verbose_name_plural = "AI Model Configurations"

    def __str__(self):
        return f"AI Config - {self.modelName}"

class BackupLog(models.Model):
    date = models.DateTimeField(auto_now_add=True)
    status = models.CharField(max_length=50)
    size = models.CharField(max_length=50)

    class Meta:
        verbose_name = "Backup Log"
        verbose_name_plural = "Backup Logs"

    def __str__(self):
        return f"Backup {self.date} - {self.status}"
