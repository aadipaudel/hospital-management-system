from django.contrib import admin
from .models import Doctor

@admin.register(Doctor)
class DoctorAdmin(admin.ModelAdmin):
    list_display = ('user', 'specialization', 'phone', 'available_days')
    search_fields = ('user__first_name', 'user__last_name', 'specialization')
