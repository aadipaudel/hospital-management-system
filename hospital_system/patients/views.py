from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from accounts.decorators import role_required
from accounts.models import User
from .models import Patient
from .forms import PatientProfileForm
from appointments.models import Appointment
from prescriptions.models import Prescription


@role_required(User.Role.PATIENT)
def patient_dashboard(request):
    patient = get_object_or_404(Patient, user=request.user)
    appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')[:5]
    prescriptions = Prescription.objects.filter(appointment__patient=patient).order_by('-created_at')[:5]
    context = {
        'patient': patient,
        'appointments': appointments,
        'prescriptions': prescriptions,
    }
    return render(request, 'patients/dashboard.html', context)


@role_required(User.Role.PATIENT)
def edit_profile(request):
    patient = get_object_or_404(Patient, user=request.user)
    if request.method == 'POST':
        form = PatientProfileForm(request.POST, instance=patient)
        if form.is_valid():
            form.save()
            messages.success(request, 'Profile updated.')
            return redirect('patient_dashboard')
    else:
        form = PatientProfileForm(instance=patient)
    return render(request, 'patients/edit_profile.html', {'form': form})


@role_required(User.Role.PATIENT)
def my_history(request):
    patient = get_object_or_404(Patient, user=request.user)
    appointments = Appointment.objects.filter(patient=patient).order_by('-date', '-time')
    return render(request, 'patients/history.html', {'appointments': appointments, 'patient': patient})


@role_required(User.Role.ADMIN, User.Role.DOCTOR)
def patient_list(request):
    patients = Patient.objects.select_related('user').order_by('user__first_name')
    return render(request, 'patients/patient_list.html', {'patients': patients})


@role_required(User.Role.ADMIN, User.Role.DOCTOR)
def patient_detail(request, pk):
    patient = get_object_or_404(Patient, pk=pk)
    appointments = Appointment.objects.filter(patient=patient).order_by('-date')
    prescriptions = Prescription.objects.filter(appointment__patient=patient).order_by('-created_at')
    return render(request, 'patients/patient_detail.html', {
        'patient': patient, 'appointments': appointments, 'prescriptions': prescriptions,
    })
