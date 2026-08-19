# MediCare — Hospital Management System

A role-based hospital/clinic management system built with Django. Supports three roles — **Admin**, **Doctor**, and **Patient** — each with a dedicated dashboard and permissions.

## Features

- **Custom user model** with role-based access (`accounts` app)
- **Patient self-registration**, profile editing, appointment history
- **Admin-created doctor accounts** (doctors don't self-register — mirrors real clinic workflows)
- **Appointment booking** with automatic double-booking prevention (same doctor/date/time slot)
- **Appointment lifecycle**: pending → confirmed → completed / cancelled
- **Prescriptions**: doctors write a prescription when completing an appointment; patients can view their prescription history
- Django admin panel fully wired up for all models
- Bootstrap 5 UI (via CDN, no build step needed)

## Project Structure

```
hospital_system/
├── accounts/        # Custom User model, auth, admin dashboard
├── patients/         # Patient model, profile, history
├── doctors/           # Doctor model, doctor dashboard, doctor directory
├── appointments/    # Booking logic + conflict validation
├── prescriptions/    # Prescription creation & viewing
├── templates/           # All HTML templates (Bootstrap 5)
└── static/                # Static files (currently empty, ready for custom CSS/JS)
```

## Setup Instructions (VS Code / local machine)

1. **Extract the project** and open the folder in VS Code.

2. **Create a virtual environment:**
   ```bash
   python -m venv venv
   # Windows
   venv\Scripts\activate
   # macOS/Linux
   source venv/bin/activate
   ```

3. **Install dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

4. **Run migrations** (the database is not included in this zip):
   ```bash
   python manage.py migrate
   ```

5. **Create your own admin/superuser:**
   ```bash
   python manage.py createsuperuser
   ```
   When prompted, you can set any username/password. After creating it, open the Django shell to set its role to admin:
   ```bash
   python manage.py shell
   ```
   ```python
   from accounts.models import User
   u = User.objects.get(username='YOUR_USERNAME')
   u.role = 'admin'
   u.save()
   exit()
   ```

6. **Run the development server:**
   ```bash
   python manage.py runserver
   ```
   Visit `http://127.0.0.1:8000/`

## How to demo the full workflow

1. Log in as your admin account → go to **Add Doctor** → create a doctor.
2. Log out → click **Sign Up** → register as a patient.
3. Log in as the patient → **Find Doctor** → **Book Appointment**.
4. Log out → log in as the doctor → confirm the appointment → write a prescription (this auto-marks the appointment "completed").
5. Log back in as the patient → check **My Appointments** / **Full History** to see the completed appointment and prescription.

## Notes for your report/viva

- **Custom User model**: `accounts.User` extends `AbstractUser` with a `role` field (`admin`/`doctor`/`patient`). Set via `AUTH_USER_MODEL` in settings.
- **Access control**: implemented via a custom `@role_required(*roles)` decorator (`accounts/decorators.py`) rather than Django's default groups/permissions — simpler to explain in a viva.
- **Conflict prevention**: `Appointment` model has `unique_together = ('doctor', 'date', 'time')` at the DB level, plus form-level validation with a friendly error message.
- **One-to-one relations**: `Patient`/`Doctor` → `User` (profile extension pattern), and `Prescription` → `Appointment` (one prescription per visit).
- Database used: **SQLite** (default, zero-config). Swap `DATABASES` in `settings.py` for PostgreSQL/MySQL if you want to demonstrate production-readiness.

## Suggested extensions (if you have extra time)

- Email notifications on appointment confirmation (Django's `send_mail`)
- A doctor availability calendar (block out specific dates, not just weekdays)
- PDF export of prescriptions (`reportlab` or `weasyprint`)
- Search/filter on the patient and doctor list pages
