from django.contrib import admin
from .models import BloodRequest

@admin.register(BloodRequest)
class BloodRequestAdmin(admin.ModelAdmin):
    list_display = ("patient_name", "blood_group", "hospital_name", "required_date", "status", "created_at")
    list_filter = ("status", "blood_group", "required_date")
    search_fields = ("patient_name", "hospital_name", "location", "contact_number")
    list_editable = ("status",)
