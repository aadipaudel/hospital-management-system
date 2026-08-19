from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from accounts.decorators import role_required
from accounts.models import User
from .models import Doctor
from appointments.models import Appointment


@role_required(User.Role.DOCTOR)
def doctor_dashboard(request):
    doctor = get_object_or_404(Doctor, user=request.user)
    appointments = Appointment.objects.filter(doctor=doctor).order_by('date', 'time')
    upcoming = appointments.filter(status__in=['pending', 'confirmed'])
    context = {
        'doctor': doctor,
        'upcoming': upcoming[:10],
        'total_appointments': appointments.count(),
        'pending_count': appointments.filter(status='pending').count(),
    }
    return render(request, 'doctors/dashboard.html', context)


@role_required(User.Role.ADMIN, User.Role.PATIENT, User.Role.DOCTOR)
def doctor_list(request):
    doctors = Doctor.objects.select_related('user').all()
    specialization = request.GET.get('specialization')
    if specialization:
        doctors = doctors.filter(specialization__icontains=specialization)
    return render(request, 'doctors/doctor_list.html', {'doctors': doctors, 'query': specialization or ''})


@role_required(User.Role.ADMIN, User.Role.PATIENT, User.Role.DOCTOR)
def doctor_detail(request, pk):
    doctor = get_object_or_404(Doctor, pk=pk)
    return render(request, 'doctors/doctor_detail.html', {'doctor': doctor})
