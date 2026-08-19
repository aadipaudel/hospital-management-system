from django.contrib import admin
from .models import Patient

@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('user', 'gender', 'phone', 'blood_group', 'created_at')
    search_fields = ('user__first_name', 'user__last_name', 'phone')
