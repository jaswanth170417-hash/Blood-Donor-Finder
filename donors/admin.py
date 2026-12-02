from django.contrib import admin
from .models import Donor

@admin.register(Donor)
class DonorAdmin(admin.ModelAdmin):
    list_display = ("full_name", "blood_group", "city", "district", "state", "availability", "created_at")
    list_filter = ("blood_group", "state", "availability", "gender")
    search_fields = ("full_name", "phone", "email", "city", "district")
