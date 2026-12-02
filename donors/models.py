from django.conf import settings
from django.db import models

class Donor(models.Model):
    GENDER_CHOICES = [("Female", "Female"), ("Male", "Male"), ("Other", "Other"), ("Prefer not to say", "Prefer not to say")]
    BLOOD_GROUPS = [(x, x) for x in ["A+", "A-", "B+", "B-", "AB+", "AB-", "O+", "O-"]]
    user = models.OneToOneField(settings.AUTH_USER_MODEL, on_delete=models.CASCADE, related_name="donor_profile")
    full_name = models.CharField(max_length=120)
    age = models.PositiveSmallIntegerField()
    gender = models.CharField(max_length=20, choices=GENDER_CHOICES)
    blood_group = models.CharField(max_length=3, choices=BLOOD_GROUPS)
    phone = models.CharField(max_length=15)
    email = models.EmailField()
    state = models.CharField(max_length=80)
    district = models.CharField(max_length=80)
    city = models.CharField(max_length=80)
    address = models.TextField(max_length=500)
    availability = models.BooleanField(default=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self):
        return f"{self.full_name} ({self.blood_group})"
