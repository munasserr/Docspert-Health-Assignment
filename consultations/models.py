from django.db import models
from patients.models import Patient

class Consultation(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='consultations')
    symptoms = models.TextField()
    diagnosis = models.TextField(blank=True, null=True)
    created_at = models.DateTimeField(auto_now_add=True)
    ai_summary = models.TextField(blank=True, null=True)

    def __str__(self):
        return f"Consultation on {self.created_at.date()} for {self.patient.full_name}"
