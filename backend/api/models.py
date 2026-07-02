from django.db import models
from django.contrib.auth.models import User

class UserProfile(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name="profile")
    questionnaire_answers = models.JSONField(default=dict, blank=True)
    medical_history_book = models.TextField(default="", blank=True)
    avoid_ingredients = models.JSONField(default=list, blank=True)
    severe_ingredients = models.JSONField(default=list, blank=True)
    whatsapp_number = models.CharField(max_length=20, default="", blank=True, db_index=True)
    whatsapp_connected = models.BooleanField(default=False)
    
    def __str__(self):
        return f"{self.user.username}'s Medical Profile"
