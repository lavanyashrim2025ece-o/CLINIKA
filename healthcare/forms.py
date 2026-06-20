from django import forms
from django.contrib.auth.forms import UserCreationForm
from .models import (
    User,
    Patient,
    HealthRecord,
    MedicalReport,
    Appointment,
    Reminder,
    PreventiveReminder,
    Recommendation,
    Feedback
)

class CustomUserCreationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    role = forms.ChoiceField(
        choices=(
            ('patient', 'Patient'),
            ('doctor', 'Doctor')
        ),
        widget=forms.Select(attrs={'class': 'form-select'}),
        required=True
    )

    class Meta(UserCreationForm.Meta):
        model = User
        fields = UserCreationForm.Meta.fields + ('email', 'role')

    def save(self, commit=True):
        user = super().save(commit=False)
        user.email = self.cleaned_data['email']
        user.role = self.cleaned_data['role']
        if commit:
            user.save()
        return user


class PatientProfileForm(forms.ModelForm):
    full_name = forms.CharField(max_length=150, required=False)
    
    class Meta:
        model = Patient
        fields = ['age', 'gender', 'blood_group', 'phone', 'address', 'emergency_contact']
        widgets = {
            'age': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Age'}),
            'gender': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Gender'}),
            'blood_group': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Blood Group (e.g. O+, A-)'}),
            'phone': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Phone Number'}),
            'address': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Address'}),
            'emergency_contact': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Emergency Contact Number or Name'}),
        }


class HealthRecordForm(forms.ModelForm):
    class Meta:
        model = HealthRecord
        fields = ['blood_pressure', 'blood_sugar', 'weight', 'heart_rate', 'cholesterol', 'notes', 'recorded_date']
        widgets = {
            'blood_pressure': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. 120/80 mmHg'}),
            'blood_sugar': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mg/dL'}),
            'weight': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'Weight (kg)'}),
            'heart_rate': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'bpm'}),
            'cholesterol': forms.NumberInput(attrs={'class': 'form-control', 'placeholder': 'mg/dL'}),
            'notes': forms.Textarea(attrs={'class': 'form-control', 'rows': 3, 'placeholder': 'Doctor Notes / Physical Symptoms'}),
            'recorded_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class MedicalReportForm(forms.ModelForm):
    class Meta:
        model = MedicalReport
        fields = ['report_type', 'title', 'file']
        widgets = {
            'report_type': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'e.g. Blood Test Report, Chest X-Ray'}),
            'file': forms.FileInput(attrs={'class': 'form-control'}),
        }


class AppointmentForm(forms.ModelForm):
    class Meta:
        model = Appointment
        fields = ['doctor', 'appointment_date', 'appointment_time']
        widgets = {
            'doctor': forms.Select(attrs={'class': 'form-select'}),
            'appointment_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'appointment_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
        }


class ReminderForm(forms.ModelForm):
    class Meta:
        model = Reminder
        fields = ['medicine_name', 'reminder_time', 'start_date', 'end_date']
        widgets = {
            'medicine_name': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Medicine Name'}),
            'reminder_time': forms.TimeInput(attrs={'class': 'form-control', 'type': 'time'}),
            'start_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
            'end_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class PreventiveReminderForm(forms.ModelForm):
    class Meta:
        model = PreventiveReminder
        fields = ['checkup_type', 'title', 'due_date']
        widgets = {
            'checkup_type': forms.Select(attrs={'class': 'form-select'}),
            'title': forms.TextInput(attrs={'class': 'form-control', 'placeholder': 'Checkup title (e.g. Annual Dental Exam, Flu Vaccine)'}),
            'due_date': forms.DateInput(attrs={'class': 'form-control', 'type': 'date'}),
        }


class RecommendationForm(forms.ModelForm):
    class Meta:
        model = Recommendation
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Add dietary advice, lifestyle recommendations, or critical actions...'}),
        }


class FeedbackForm(forms.ModelForm):
    class Meta:
        model = Feedback
        fields = ['message']
        widgets = {
            'message': forms.Textarea(attrs={'class': 'form-control', 'rows': 4, 'placeholder': 'Share feedback about your care, wellness experience, or recent records...'}),
        }
