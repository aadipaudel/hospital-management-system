from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages
from django.contrib.auth.decorators import login_required

from accounts.decorators import role_required
from accounts.models import User
from .models import Appointment
from .forms import AppointmentForm
from patients.models import Patient
from doctors.models import Doctor


@role_required(User.Role.PATIENT)
def book_appointment(request):
    patient = get_object_or_404(Patient, user=request.user)
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appointment = form.save(commit=False)
            appointment.patient = patient
            appointment.status = 'pending'
            appointment.save()
            messages.success(request, 'Appointment requested. Awaiting doctor confirmation.')
            return redirect('patient_dashboard')
    else:
        form = AppointmentForm()
    return render(request, 'appointments/book_appointment.html', {'form': form})


@login_required
def appointment_list(request):
    user = request.user
    if user.is_doctor:
        doctor = get_object_or_404(Doctor, user=user)
        appointments = Appointment.objects.filter(doctor=doctor).select_related('patient__user')
    elif user.is_patient:
        patient = get_object_or_404(Patient, user=user)
        appointments = Appointment.objects.filter(patient=patient).select_related('doctor__user')
    else:
        appointments = Appointment.objects.select_related('doctor__user', 'patient__user').all()

    status = request.GET.get('status')
    if status:
        appointments = appointments.filter(status=status)

    return render(request, 'appointments/appointment_list.html', {
        'appointments': appointments,
        'status': status or '',
    })


@role_required(User.Role.DOCTOR)
def update_appointment_status(request, pk, new_status):
    doctor = get_object_or_404(Doctor, user=request.user)
    appointment = get_object_or_404(Appointment, pk=pk, doctor=doctor)
    valid_statuses = dict(Appointment.STATUS_CHOICES)
    if new_status in valid_statuses:
        appointment.status = new_status
        appointment.save()
        messages.success(request, f'Appointment marked as {valid_statuses[new_status]}.')
    return redirect('appointment_list')


@login_required
def cancel_appointment(request, pk):
    appointment = get_object_or_404(Appointment, pk=pk)
    user = request.user
    allowed = (
        (user.is_patient and appointment.patient.user == user) or
        (user.is_doctor and appointment.doctor.user == user) or
        user.is_admin_role or user.is_superuser
    )
    if not allowed:
        messages.error(request, "You don't have permission to cancel this appointment.")
        return redirect('appointment_list')

    appointment.status = 'cancelled'
    appointment.save()
    messages.success(request, 'Appointment cancelled.')
    return redirect('appointment_list')
