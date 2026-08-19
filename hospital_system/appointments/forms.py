from django import forms
from .models import Appointment
from doctors.models import Doctor


class AppointmentForm(forms.ModelForm):
    doctor = forms.ModelChoiceField(
        queryset=Doctor.objects.select_related('user').all(),
        widget=forms.Select(attrs={'class': 'form-control'}),
    )

    class Meta:
        model = Appointment
        fields = ['doctor', 'date', 'time', 'reason']
        widgets = {
            'date': forms.DateInput(attrs={'type': 'date', 'class': 'form-control'}),
            'time': forms.TimeInput(attrs={'type': 'time', 'class': 'form-control'}),
            'reason': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Briefly describe your reason for visit'}),
        }

    def clean(self):
        cleaned_data = super().clean()
        doctor = cleaned_data.get('doctor')
        date = cleaned_data.get('date')
        time = cleaned_data.get('time')
        if doctor and date and time:
            clash = Appointment.objects.filter(
                doctor=doctor, date=date, time=time
            ).exclude(status='cancelled')
            if self.instance.pk:
                clash = clash.exclude(pk=self.instance.pk)
            if clash.exists():
                raise forms.ValidationError(
                    'This doctor already has an appointment at that date and time. Please choose another slot.'
                )
        return cleaned_data
