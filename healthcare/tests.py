from django.test import TestCase
from django.contrib.auth import get_user_model
import datetime
from healthcare.models import Patient, HealthRecord, HealthAlert, Doctor


User = get_user_model()

class UserTest(TestCase):

    def test_user_creation(self):

        user = User.objects.create_user(
            username="testuser",
            password="12345"
        )

        self.assertEqual(
            user.username,
            "testuser"
        )


class HealthcareSystemTest(TestCase):

    def setUp(self):
        # Create Patient User & Profile
        self.patient_user = User.objects.create_user(
            username="testpatient",
            password="password123",
            role="patient"
        )
        self.patient = Patient.objects.create(
            user=self.patient_user,
            age=30,
            gender="Male",
            blood_group="O+"
        )

        # Create Doctor User & Profile
        self.doctor_user = User.objects.create_user(
            username="testdoctor",
            password="password123",
            role="doctor"
        )
        self.doctor = Doctor.objects.create(
            user=self.doctor_user,
            name="Test Doctor",
            specialization="General Medicine",
            email="doc@test.com"
        )

    def test_alert_generation_normal(self):
        # Log a record with normal values
        HealthRecord.objects.create(
            patient=self.patient,
            blood_pressure="120/80",
            blood_sugar=95,
            weight=70.0,
            heart_rate=72,
            cholesterol=180,
            recorded_date=datetime.date.today()
        )
        # Verify no alerts created
        alerts = HealthAlert.objects.filter(patient=self.patient)
        self.assertEqual(alerts.count(), 0)

    def test_alert_generation_elevated(self):
        # Log a record with elevated blood pressure and sugar
        HealthRecord.objects.create(
            patient=self.patient,
            blood_pressure="145/95",  # Elevated (> 140/90)
            blood_sugar=150,          # Elevated (> 140)
            weight=70.0,
            heart_rate=72,
            cholesterol=180,
            recorded_date=datetime.date.today()
        )
        # Verify alerts were created automatically
        alerts = HealthAlert.objects.filter(patient=self.patient)
        self.assertTrue(alerts.count() >= 2)
        
        messages = [a.alert_message for a in alerts]
        self.assertTrue(any("blood pressure" in msg.lower() for msg in messages))
        self.assertTrue(any("blood sugar" in msg.lower() for msg in messages))


class PatientViewsRenderingTest(TestCase):

    def setUp(self):
        self.patient_user = User.objects.create_user(
            username="testpatient",
            password="password123",
            role="patient"
        )
        self.patient = Patient.objects.create(
            user=self.patient_user,
            age=30,
            gender="Male",
            blood_group="O+"
        )

    def test_patient_views_render_successfully(self):
        from django.urls import reverse
        self.client.login(username="testpatient", password="password123")
        views_to_test = [
            'dashboard',
            'records',
            'add_record',
            'reports',
            'appointments',
            'reminders',
            'health_monitor',
            'alerts',
        ]
        for view_name in views_to_test:
            response = self.client.get(reverse(view_name))
            self.assertEqual(
                response.status_code,
                200,
                f"View {view_name} failed to render with status {response.status_code}."
            )
