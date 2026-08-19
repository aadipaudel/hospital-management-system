from django.shortcuts import render, redirect, get_object_or_404
from django.contrib import messages

from accounts.decorators import role_required
from accounts.models import User
from .models import Prescription
from .forms import PrescriptionForm
from appointments.models import Appointment
from doctors.models import Doctor


@role_required(User.Role.DOCTOR)
def create_prescription(request, appointment_id):
    doctor = get_object_or_404(Doctor, user=request.user)
    appointment = get_object_or_404(Appointment, pk=appointment_id, doctor=doctor)

    if hasattr(appointment, 'prescription'):
        messages.info(request, 'A prescription already exists for this appointment.')
        return redirect('prescription_detail', pk=appointment.prescription.pk)

    if request.method == 'POST':
        form = PrescriptionForm(request.POST)
        if form.is_valid():
            prescription = form.save(commit=False)
            prescription.appointment = appointment
            prescription.save()
            appointment.status = 'completed'
            appointment.save()
            messages.success(request, 'Prescription saved and appointment marked completed.')
            return redirect('doctor_dashboard')
    else:
        form = PrescriptionForm()
    return render(request, 'prescriptions/create_prescription.html', {'form': form, 'appointment': appointment})


def prescription_detail(request, pk):
    prescription = get_object_or_404(Prescription, pk=pk)
    user = request.user
    allowed = (
        (user.is_patient and prescription.appointment.patient.user == user) or
        (user.is_doctor and prescription.appointment.doctor.user == user) or
        user.is_admin_role or user.is_superuser
    )
    if not allowed:
        messages.error(request, "You don't have permission to view this prescription.")
        return redirect('dashboard')
    return render(request, 'prescriptions/prescription_detail.html', {'prescription': prescription})
