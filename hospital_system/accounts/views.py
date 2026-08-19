from django.contrib.auth import login, logout, authenticate
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.shortcuts import render, redirect
from django.db import transaction

from .forms import PatientSignUpForm, DoctorCreationForm, LoginForm
from .decorators import role_required
from .models import User
from patients.models import Patient
from doctors.models import Doctor


def signup_patient(request):
    if request.method == 'POST':
        form = PatientSignUpForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                Patient.objects.create(
                    user=user,
                    date_of_birth=form.cleaned_data['date_of_birth'],
                    gender=form.cleaned_data['gender'],
                    phone=form.cleaned_data['phone'],
                    address=form.cleaned_data['address'],
                )
            login(request, user)
            messages.success(request, 'Account created successfully. Welcome!')
            return redirect('dashboard')
    else:
        form = PatientSignUpForm()
    return render(request, 'accounts/signup_patient.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
    if request.method == 'POST':
        form = LoginForm(request.POST)
        if form.is_valid():
            user = authenticate(
                request,
                username=form.cleaned_data['username'],
                password=form.cleaned_data['password'],
            )
            if user is not None:
                login(request, user)
                return redirect('dashboard')
            messages.error(request, 'Invalid username or password.')
    else:
        form = LoginForm()
    return render(request, 'accounts/login.html', {'form': form})


def logout_view(request):
    logout(request)
    return redirect('login')


@login_required
def dashboard(request):
    user = request.user
    if user.is_admin_role or user.is_superuser:
        return redirect('admin_dashboard')
    elif user.is_doctor:
        return redirect('doctor_dashboard')
    else:
        return redirect('patient_dashboard')


@role_required(User.Role.ADMIN)
def admin_dashboard(request):
    context = {
        'total_patients': Patient.objects.count(),
        'total_doctors': Doctor.objects.count(),
    }
    from appointments.models import Appointment
    context['total_appointments'] = Appointment.objects.count()
    context['pending_appointments'] = Appointment.objects.filter(status='pending').count()
    return render(request, 'accounts/admin_dashboard.html', context)


@role_required(User.Role.ADMIN)
def create_doctor(request):
    if request.method == 'POST':
        form = DoctorCreationForm(request.POST)
        if form.is_valid():
            with transaction.atomic():
                user = form.save()
                Doctor.objects.create(
                    user=user,
                    specialization=form.cleaned_data['specialization'],
                    phone=form.cleaned_data['phone'],
                    qualification=form.cleaned_data['qualification'],
                    available_days=form.cleaned_data['available_days'],
                )
            messages.success(request, f"Doctor account for {user.get_full_name()} created.")
            return redirect('admin_dashboard')
    else:
        form = DoctorCreationForm()
    return render(request, 'accounts/create_doctor.html', {'form': form})
