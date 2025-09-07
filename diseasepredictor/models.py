from django.db import models
from accounts.models import AppUser

class PredictedDisease(models.Model):
    user = models.ForeignKey(AppUser, on_delete=models.CASCADE, related_name="predictions", null=True, blank=True)
    diseases = models.JSONField(default=list)  # list of top predicted diseases
    diseases_prob = models.JSONField(default=list)  # list of probabilities
    consult_doctor = models.CharField(max_length=100, default="General Physician")
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Prediction for {self.user.email if self.user else 'Anonymous'}"
