from django.db import models
from django.contrib.auth.models import AbstractUser

class User(AbstractUser):
    ROLE_CHOICES = (
        ('patient', 'Patient'),
        ('doctor', 'Doctor'),
        ('admin', 'Admin'),
    )
    role = models.CharField(max_length=20, choices=ROLE_CHOICES, default='patient')

    def is_patient(self):
        return self.role == 'patient'

    def is_doctor(self):
        return self.role == 'doctor'

    def is_admin_role(self):
        return self.role == 'admin' or self.is_superuser


class Patient(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='patient')
    age = models.IntegerField(null=True, blank=True)
    gender = models.CharField(max_length=20, null=True, blank=True)
    blood_group = models.CharField(max_length=10, null=True, blank=True)
    phone = models.CharField(max_length=20, null=True, blank=True)
    address = models.TextField(null=True, blank=True)
    emergency_contact = models.CharField(max_length=100, null=True, blank=True)
    is_high_risk = models.BooleanField(default=False)

    def __str__(self):
        return self.user.get_full_name() or self.user.username


class Doctor(models.Model):
    user = models.OneToOneField(User, on_delete=models.CASCADE, related_name='doctor')
    name = models.CharField(max_length=100)
    specialization = models.CharField(max_length=100)
    phone = models.CharField(max_length=20, null=True, blank=True)
    email = models.EmailField()

    def __str__(self):
        return f"Dr. {self.name} ({self.specialization})"


class HealthRecord(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='records')
    blood_pressure = models.CharField(max_length=20, help_text="e.g. 120/80")
    blood_sugar = models.IntegerField(help_text="mg/dL")
    weight = models.FloatField(help_text="kg")
    heart_rate = models.IntegerField(help_text="bpm")
    cholesterol = models.IntegerField(help_text="mg/dL")
    notes = models.TextField(blank=True, null=True)
    recorded_date = models.DateField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Record for {self.patient} on {self.recorded_date}"

    def save(self, *args, **kwargs):
        is_new = self.pk is None
        super().save(*args, **kwargs)
        
        # Automatically monitor metrics and generate alerts
        if is_new:
            self.generate_alerts()

    def generate_alerts(self):
        alerts_to_create = []

        # 1. Blood Pressure Check (> 140/90)
        try:
            parts = self.blood_pressure.split('/')
            if len(parts) == 2:
                systolic = int(parts[0].strip())
                diastolic = int(parts[1].strip())
                if systolic > 140 or diastolic > 90:
                    alerts_to_create.append(
                        f"Elevated blood pressure detected: {self.blood_pressure} mmHg. (Threshold: 140/90)"
                    )
        except (ValueError, AttributeError):
            pass

        # 2. Blood Sugar Check (Normal fasting < 100, post-meal < 140)
        if self.blood_sugar > 140:
            alerts_to_create.append(
                f"Elevated blood sugar detected: {self.blood_sugar} mg/dL. Normal range is typically under 140 mg/dL."
            )
        elif self.blood_sugar < 70:
            alerts_to_create.append(
                f"Low blood sugar detected: {self.blood_sugar} mg/dL (Hypoglycemia risk)."
            )

        # 3. Heart Rate Check (Safe range: 60 - 100 bpm)
        if self.heart_rate > 100:
            alerts_to_create.append(
                f"Elevated heart rate detected: {self.heart_rate} bpm (Tachycardia range)."
            )
        elif self.heart_rate < 60:
            alerts_to_create.append(
                f"Low heart rate detected: {self.heart_rate} bpm (Bradycardia range)."
            )

        # 4. Weight Changes Significantly (> 5% change from the previous record)
        previous_record = HealthRecord.objects.filter(
            patient=self.patient
        ).exclude(pk=self.pk).order_by('-recorded_date', '-created_at').first()

        if previous_record and previous_record.weight:
            weight_diff = abs(self.weight - previous_record.weight)
            pct_change = (weight_diff / previous_record.weight) * 100
            if pct_change >= 5.0:
                alerts_to_create.append(
                    f"Significant weight change detected: {self.weight} kg (changed by {pct_change:.1f}% from {previous_record.weight} kg on {previous_record.recorded_date})."
                )

        # 5. Trend Check (last 5 blood pressure readings elevated)
        recent_records = HealthRecord.objects.filter(
            patient=self.patient
        ).order_by('-recorded_date', '-created_at')[:5]
        
        elevated_count = 0
        for rec in recent_records:
            try:
                parts = rec.blood_pressure.split('/')
                if len(parts) == 2:
                    sys = int(parts[0].strip())
                    dia = int(parts[1].strip())
                    if sys > 130 or dia > 85:
                        elevated_count += 1
            except (ValueError, AttributeError):
                pass
        
        if elevated_count >= 5:
            alerts_to_create.append(
                "Your blood pressure readings have been elevated for the last 5 records."
            )

        # 6. Blood sugar risk trend
        recent_sugar = list(HealthRecord.objects.filter(
            patient=self.patient
        ).order_by('-recorded_date', '-created_at')[:3].values_list('blood_sugar', flat=True))
        
        if len(recent_sugar) >= 3 and all(s > 125 for s in recent_sugar):
            alerts_to_create.append(
                "Your blood sugar trend indicates possible risk. Multiple consecutive elevated readings."
            )

        # Save all generated alerts to HealthAlert model
        for msg in alerts_to_create:
            HealthAlert.objects.create(
                patient=self.patient,
                alert_message=msg
            )


class MedicalReport(models.Model):
    REPORT_TYPES = (
        ('pdf', 'PDF Medical Report'),
        ('lab', 'Lab Report'),
        ('prescription', 'Prescription'),
    )
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='reports')
    report_type = models.CharField(max_length=20, choices=REPORT_TYPES)
    title = models.CharField(max_length=200)
    file = models.FileField(upload_to='medical_reports/')
    uploaded_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"{self.title} ({self.get_report_type_display()})"


class Appointment(models.Model):
    STATUS_CHOICES = (
        ('pending', 'Pending'),
        ('approved', 'Approved'),
        ('cancelled', 'Cancelled'),
    )
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='appointments')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='appointments')
    appointment_date = models.DateField()
    appointment_time = models.TimeField()
    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default='pending')

    def __str__(self):
        return f"Appointment for {self.patient} with {self.doctor} on {self.appointment_date}"


class Reminder(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='reminders')
    medicine_name = models.CharField(max_length=100)
    reminder_time = models.TimeField()
    start_date = models.DateField()
    end_date = models.DateField()

    def __str__(self):
        return f"{self.medicine_name} at {self.reminder_time} for {self.patient}"


class PreventiveReminder(models.Model):
    CHECKUP_TYPES = (
        ('annual', 'Annual Checkup'),
        ('vaccination', 'Vaccination'),
        ('blood_test', 'Blood Test'),
        ('screening', 'Health Screening'),
    )
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='preventive_reminders')
    checkup_type = models.CharField(max_length=20, choices=CHECKUP_TYPES)
    title = models.CharField(max_length=100)
    due_date = models.DateField()
    status = models.CharField(max_length=20, choices=[('pending', 'Pending'), ('completed', 'Completed')], default='pending')

    def __str__(self):
        return f"{self.get_checkup_type_display()}: {self.title} (Due {self.due_date})"


class HealthAlert(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='alerts')
    alert_message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Alert for {self.patient}: {self.alert_message[:50]}..."


class Recommendation(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='recommendations')
    doctor = models.ForeignKey(Doctor, on_delete=models.CASCADE, related_name='recommendations')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Recommendation for {self.patient} from {self.doctor} on {self.created_at.date()}"


class Feedback(models.Model):
    patient = models.ForeignKey(Patient, on_delete=models.CASCADE, related_name='feedbacks')
    message = models.TextField()
    created_at = models.DateTimeField(auto_now_add=True)

    def __str__(self):
        return f"Feedback from {self.patient} on {self.created_at.date()}"
