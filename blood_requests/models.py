from django.conf import settings
from django.db import models

class BloodRequest(models.Model):
    BLOOD_GROUPS = [(x, x) for x in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]]
    STATUS_CHOICES = [("Pending", "Pending"), ("Approved", "Approved"), ("Rejected", "Rejected")]
    requested_by = models.ForeignKey(settings.AUTH_USER_MODEL, on_delete=models.SET_NULL, null=True, blank=True, related_name="blood_requests")
    patient_name = models.CharField(max_length=120)
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUPS)
    hospital_name = models.CharField(max_length=160)
    location = models.CharField(max_length=200)
    contact_number = models.CharField(max_length=15)
    required_date = models.DateField()
    description = models.TextField(blank=True, max_length=1000)
    status = models.CharField(max_length=10, choices=STATUS_CHOICES, default="Pending")
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.patient_name} - {self.blood_group} ({self.status})"
