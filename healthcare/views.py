import json
from io import BytesIO
from datetime import date

from django.shortcuts import render, redirect, get_object_or_404
from django.contrib.auth import login, authenticate, logout
from django.contrib.auth.decorators import login_required
from django.contrib import messages
from django.http import FileResponse, HttpResponse, Http404

from reportlab.lib.pagesizes import letter
from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib import colors

from .models import (
    User,
    Patient,
    Doctor,
    HealthRecord,
    MedicalReport,
    Appointment,
    Reminder,
    PreventiveReminder,
    HealthAlert,
    Recommendation,
    Feedback
)

from .forms import (
    CustomUserCreationForm,
    PatientProfileForm,
    HealthRecordForm,
    MedicalReportForm,
    AppointmentForm,
    ReminderForm,
    PreventiveReminderForm,
    RecommendationForm,
    FeedbackForm
)


def index(request):
    if request.user.is_authenticated:
        if request.user.role == 'doctor':
            return redirect('doctor_dashboard')
        elif request.user.role == 'admin' or request.user.is_superuser:
            return redirect('admin_dashboard')
        else:
            return redirect('dashboard')
    return render(request, 'index.html')


def register_view(request):
    if request.user.is_authenticated:
        return redirect('dashboard')
        
    form = CustomUserCreationForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        user = form.save()
        # Create profile dynamically
        if user.role == 'patient':
            Patient.objects.create(user=user)
        elif user.role == 'doctor':
            Doctor.objects.create(
                user=user,
                name=user.get_full_name() or user.username,
                specialization='General Medicine',
                email=user.email
            )
        
        login(request, user)
        messages.success(request, "Registration successful!")
        
        if user.role == 'doctor':
            return redirect('doctor_dashboard')
        return redirect('dashboard')

    return render(request, 'register.html', {'form': form})


def login_view(request):
    if request.user.is_authenticated:
        if request.user.role == 'doctor':
            return redirect('doctor_dashboard')
        elif request.user.role == 'admin' or request.user.is_superuser:
            return redirect('admin_dashboard')
        return redirect('dashboard')

    if request.method == "POST":
        username = request.POST.get('username')
        password = request.POST.get('password')

        user = authenticate(request, username=username, password=password)
        if user is not None:
            login(request, user)
            messages.success(request, f"Welcome back, {user.username}!")
            if user.role == 'doctor':
                return redirect('doctor_dashboard')
            elif user.role == 'admin' or user.is_superuser:
                return redirect('admin_dashboard')
            return redirect('dashboard')
        else:
            messages.error(request, "Invalid username or password.")

    return render(request, 'login.html')


def logout_view(request):
    logout(request)
    messages.info(request, "Logged out successfully.")
    return redirect('home')


@login_required
def dashboard(request):
    if request.user.role == 'doctor':
        return redirect('doctor_dashboard')
    elif request.user.role == 'admin' or request.user.is_superuser:
        return redirect('admin_dashboard')

    patient, _ = Patient.objects.get_or_create(user=request.user)
    
    records = HealthRecord.objects.filter(patient=patient).order_by('-recorded_date', '-id')[:5]
    appointments = Appointment.objects.filter(patient=patient).order_by('appointment_date', 'appointment_time')[:5]
    alerts = HealthAlert.objects.filter(patient=patient).order_by('-created_at')[:5]
    reminders = Reminder.objects.filter(patient=patient).order_by('reminder_time')[:5]
    preventive = PreventiveReminder.objects.filter(patient=patient, status='pending').order_by('due_date')[:5]
    recommendations = Recommendation.objects.filter(patient=patient).order_by('-created_at')[:5]

    # Latest record stats
    latest_record = HealthRecord.objects.filter(patient=patient).order_by('-recorded_date', '-id').first()
    
    context = {
        'patient': patient,
        'records': records,
        'appointments': appointments,
        'alerts': alerts,
        'reminders': reminders,
        'preventive': preventive,
        'recommendations': recommendations,
        'latest_record': latest_record
    }
    return render(request, 'dashboard.html', context)


@login_required
def profile_view(request):
    if request.user.role == 'doctor':
        return redirect('doctor_dashboard')
        
    patient, _ = Patient.objects.get_or_create(user=request.user)
    
    if request.method == 'POST':
        user_form = PatientProfileForm(request.POST, instance=patient)
        # Update user first and last name
        first_name = request.POST.get('first_name')
        last_name = request.POST.get('last_name')
        email = request.POST.get('email')
        
        if user_form.is_valid():
            user_form.save()
            request.user.first_name = first_name
            request.user.last_name = last_name
            request.user.email = email
            request.user.save()
            messages.success(request, "Profile updated successfully!")
            return redirect('profile')
    else:
        user_form = PatientProfileForm(instance=patient)

    return render(request, 'profile.html', {
        'form': user_form,
        'patient': patient
    })


@login_required
def health_records(request):
    if request.user.role == 'doctor':
        return redirect('doctor_dashboard')
        
    patient, _ = Patient.objects.get_or_create(user=request.user)
    records = HealthRecord.objects.filter(patient=patient).order_by('-recorded_date', '-id')
    record_form = HealthRecordForm()
    return render(request, 'health_records.html', {
        'patient': patient,
        'records': records,
        'record_form': record_form
    })


@login_required
def add_feedback(request):
    if request.user.role != 'patient':
        return HttpResponse("Unauthorized", status=403)

    patient, _ = Patient.objects.get_or_create(user=request.user)
    form = FeedbackForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        feedback = form.save(commit=False)
        feedback.patient = patient
        feedback.save()
        messages.success(request, "Feedback submitted successfully.")
        return redirect('records')

    return render(request, 'feedback.html', {
        'form': form,
        'patient': patient
    })


@login_required
def add_patient_record(request, patient_id):
    if request.user.role != 'doctor' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    patient = get_object_or_404(Patient, pk=patient_id)
    form = HealthRecordForm(request.POST or None)

    if request.method == 'POST' and form.is_valid():
        record = form.save(commit=False)
        record.patient = patient
        record.save()
        messages.success(request, f"Health record added for {patient.user.get_full_name() or patient.user.username}.")
        return redirect('patient_detail', patient_id=patient.id)

    return render(request, 'doctor_add_record.html', {
        'form': form,
        'patient': patient
    })


@login_required
def add_record(request):
    if request.user.role == 'doctor':
        return redirect('doctor_dashboard')

    patient, _ = Patient.objects.get_or_create(user=request.user)
    form = HealthRecordForm(request.POST or None)
    if request.method == 'POST' and form.is_valid():
        record = form.save(commit=False)
        record.patient = patient
        record.save()
        messages.success(request, "Health record added successfully.")
        return redirect('records')

    records = HealthRecord.objects.filter(patient=patient).order_by('-recorded_date', '-id')
    return render(request, 'health_records.html', {
        'patient': patient,
        'records': records,
        'record_form': form
    })


@login_required
def delete_record(request, record_id):
    if request.user.role != 'doctor' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    record = get_object_or_404(HealthRecord, pk=record_id)
    if request.method == 'POST':
        record.delete()
        messages.success(request, "Record deleted successfully.")
    return redirect('patient_detail', patient_id=record.patient.id)


@login_required
def reports_view(request):
    # Patients can only view and download their reports
    if request.user.role != 'patient':
        return HttpResponse("Unauthorized", status=403)
        
    patient, _ = Patient.objects.get_or_create(user=request.user)
    reports = MedicalReport.objects.filter(patient=patient).order_by('-uploaded_at')
    return render(request, 'reports.html', {'reports': reports, 'patient': patient})


@login_required
def upload_report(request):
    # Disabled for patients; doctors upload via patient_detail
    if request.user.role == 'patient':
        return redirect('reports')
    return redirect('doctor_dashboard')


@login_required
def upload_patient_report(request, patient_id):
    if request.user.role != 'doctor' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    patient = get_object_or_404(Patient, pk=patient_id)
    if request.method == 'POST':
        form = MedicalReportForm(request.POST, request.FILES)
        if form.is_valid():
            report = form.save(commit=False)
            report.patient = patient
            report.save()
            messages.success(request, f"Medical report uploaded for {patient.user.get_full_name() or patient.user.username}.")
        else:
            messages.error(request, "Failed to upload medical report. Check file format.")
    return redirect('patient_detail', patient_id=patient.id)


@login_required
def download_report(request, report_id):
    report = get_object_or_404(MedicalReport, pk=report_id)
    # Check accessibility (patient self, doctor, or admin)
    if (request.user.role == 'patient' and report.patient.user == request.user) or \
       (request.user.role == 'doctor') or \
       (request.user.role == 'admin' or request.user.is_superuser):
        try:
            return FileResponse(report.file.open(), as_attachment=True, filename=report.file.name.split('/')[-1])
        except FileNotFoundError:
            raise Http404("Report file not found on server.")
    else:
        return HttpResponse("Unauthorized access.", status=403)


@login_required
def appointments_view(request):
    if request.user.role == 'doctor':
        doctor, _ = Doctor.objects.get_or_create(
            user=request.user,
            defaults={'name': request.user.get_full_name() or request.user.username, 'email': request.user.email}
        )
        appointments = Appointment.objects.filter(doctor=doctor).order_by('appointment_date', 'appointment_time')
        return render(request, 'appointments.html', {'appointments': appointments})
        
    patient, _ = Patient.objects.get_or_create(user=request.user)
    appointments = Appointment.objects.filter(patient=patient).order_by('appointment_date', 'appointment_time')
    form = AppointmentForm()
    return render(request, 'appointments.html', {'appointments': appointments, 'form': form})


@login_required
def book_appointment(request):
    patient, _ = Patient.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = AppointmentForm(request.POST)
        if form.is_valid():
            appt = form.save(commit=False)
            appt.patient = patient
            appt.status = 'pending'
            appt.save()
            messages.success(request, "Appointment requested successfully!")
        else:
            messages.error(request, "Error booking appointment. Please check values.")
    return redirect('appointments')


@login_required
def cancel_appointment(request, appointment_id):
    if request.user.role == 'doctor':
        doctor = get_object_or_404(Doctor, user=request.user)
        appt = get_object_or_404(Appointment, pk=appointment_id, doctor=doctor)
    else:
        patient = get_object_or_404(Patient, user=request.user)
        appt = get_object_or_404(Appointment, pk=appointment_id, patient=patient)
        
    appt.status = 'cancelled'
    appt.save()
    messages.info(request, "Appointment status set to cancelled.")
    return redirect('appointments')


@login_required
def approve_appointment(request, appointment_id):
    if request.user.role != 'doctor' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)
        
    appt = get_object_or_404(Appointment, pk=appointment_id)
    appt.status = 'approved'
    appt.save()
    messages.success(request, "Appointment approved successfully.")
    return redirect('appointments')


@login_required
def reminders_view(request):
    if request.user.role == 'doctor':
        return redirect('doctor_dashboard')
        
    patient, _ = Patient.objects.get_or_create(user=request.user)
    reminders = Reminder.objects.filter(patient=patient).order_by('reminder_time')
    preventive = PreventiveReminder.objects.filter(patient=patient).order_by('due_date')
    
    reminder_form = ReminderForm()
    preventive_form = PreventiveReminderForm()
    
    return render(request, 'medicine.html', {
        'reminders': reminders,
        'preventive': preventive,
        'reminder_form': reminder_form,
        'preventive_form': preventive_form
    })


@login_required
def add_reminder(request):
    patient, _ = Patient.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = ReminderForm(request.POST)
        if form.is_valid():
            rem = form.save(commit=False)
            rem.patient = patient
            rem.save()
            messages.success(request, "Medicine reminder created.")
        else:
            messages.error(request, "Error creating reminder.")
    return redirect('reminders')


@login_required
def delete_reminder(request, reminder_id):
    patient, _ = Patient.objects.get_or_create(user=request.user)
    rem = get_object_or_404(Reminder, pk=reminder_id, patient=patient)
    rem.delete()
    messages.success(request, "Reminder deleted.")
    return redirect('reminders')


@login_required
def add_preventive(request):
    patient, _ = Patient.objects.get_or_create(user=request.user)
    if request.method == 'POST':
        form = PreventiveReminderForm(request.POST)
        if form.is_valid():
            rem = form.save(commit=False)
            rem.patient = patient
            rem.status = 'pending'
            rem.save()
            messages.success(request, "Preventive checkup reminder added.")
        else:
            messages.error(request, "Error creating preventive reminder.")
    return redirect('reminders')


@login_required
def health_monitor(request):
    if request.user.role == 'doctor':
        return redirect('doctor_dashboard')
        
    patient, _ = Patient.objects.get_or_create(user=request.user)
    records = HealthRecord.objects.filter(patient=patient).order_by('recorded_date')
    
    dates = [rec.recorded_date.strftime('%Y-%m-%d') for rec in records]
    sugars = [rec.blood_sugar for rec in records]
    weights = [rec.weight for rec in records]
    rates = [rec.heart_rate for rec in records]
    
    systolics = []
    diastolics = []
    for rec in records:
        try:
            parts = rec.blood_pressure.split('/')
            systolics.append(int(parts[0]))
            diastolics.append(int(parts[1]))
        except:
            systolics.append(120)
            diastolics.append(80)

    # Convert to JSON for Javascript consumption
    context = {
        'dates': json.dumps(dates),
        'sugars': json.dumps(sugars),
        'weights': json.dumps(weights),
        'rates': json.dumps(rates),
        'systolics': json.dumps(systolics),
        'diastolics': json.dumps(diastolics),
        'records': records.order_by('-recorded_date')
    }
    return render(request, 'health_monitor.html', context)


@login_required
def alerts_view(request):
    if request.user.role == 'doctor':
        return redirect('doctor_dashboard')
        
    patient, _ = Patient.objects.get_or_create(user=request.user)
    alerts = HealthAlert.objects.filter(patient=patient).order_by('-created_at')
    return render(request, 'alerts.html', {'alerts': alerts})


@login_required
def doctor_dashboard(request):
    if request.user.role != 'doctor' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)
        
    query = request.GET.get('search', '')
    patients = Patient.objects.all()
    if query:
        patients = patients.filter(
            user__username__icontains=query) | patients.filter(
            user__first_name__icontains=query) | patients.filter(
            user__last_name__icontains=query)

    selected_patient = None
    selected_records = None
    selected_patient_id = request.GET.get('patient_id')
    if selected_patient_id:
        selected_patient = get_object_or_404(Patient, pk=selected_patient_id)
        selected_records = HealthRecord.objects.filter(patient=selected_patient).order_by('-recorded_date', '-id')

    context = {
        'patients': patients,
        'search_query': query,
        'selected_patient': selected_patient,
        'selected_records': selected_records,
    }
    return render(request, 'doctor_dashboard.html', context)


@login_required
def patient_detail(request, patient_id):
    if request.user.role != 'doctor' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)

    patient = get_object_or_404(Patient, pk=patient_id)
    records = HealthRecord.objects.filter(patient=patient).order_by('-recorded_date', '-id')
    reports = MedicalReport.objects.filter(patient=patient).order_by('-uploaded_at')
    appointments = Appointment.objects.filter(patient=patient).order_by('appointment_date')
    recommendations = Recommendation.objects.filter(patient=patient).order_by('-created_at')
    
    # Graphs data
    chart_records = HealthRecord.objects.filter(patient=patient).order_by('recorded_date')
    dates = [rec.recorded_date.strftime('%Y-%m-%d') for rec in chart_records]
    sugars = [rec.blood_sugar for rec in chart_records]
    weights = [rec.weight for rec in chart_records]
    rates = [rec.heart_rate for rec in chart_records]
    
    systolics = []
    diastolics = []
    for rec in chart_records:
        try:
            parts = rec.blood_pressure.split('/')
            systolics.append(int(parts[0]))
            diastolics.append(int(parts[1]))
        except:
            systolics.append(120)
            diastolics.append(80)

    rec_form = RecommendationForm()
    report_form = MedicalReportForm()

    context = {
        'patient': patient,
        'records': records,
        'reports': reports,
        'appointments': appointments,
        'recommendations': recommendations,
        'dates': json.dumps(dates),
        'sugars': json.dumps(sugars),
        'weights': json.dumps(weights),
        'rates': json.dumps(rates),
        'systolics': json.dumps(systolics),
        'diastolics': json.dumps(diastolics),
        'rec_form': rec_form,
        'report_form': report_form
    }
    return render(request, 'patient_detail.html', context)


@login_required
def add_recommendation(request, patient_id):
    if request.user.role != 'doctor' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)
        
    patient = get_object_or_404(Patient, pk=patient_id)
    doctor, _ = Doctor.objects.get_or_create(user=request.user, defaults={'name': request.user.get_full_name() or request.user.username, 'email': request.user.email})
    
    if request.method == 'POST':
        form = RecommendationForm(request.POST)
        if form.is_valid():
            rec = form.save(commit=False)
            rec.patient = patient
            rec.doctor = doctor
            rec.save()
            messages.success(request, "Clinical recommendation added.")
        else:
            messages.error(request, "Failed to save recommendation.")
            
    return redirect('patient_detail', patient_id=patient.id)


@login_required
def toggle_risk(request, patient_id):
    if request.user.role != 'doctor' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)
        
    patient = get_object_or_404(Patient, pk=patient_id)
    patient.is_high_risk = not patient.is_high_risk
    patient.save()
    messages.success(request, f"Patient marked as {'HIGH RISK' if patient.is_high_risk else 'Normal Risk'}.")
    return redirect('patient_detail', patient_id=patient.id)


@login_required
def admin_dashboard(request):
    if request.user.role != 'admin' and not request.user.is_superuser:
        return HttpResponse("Unauthorized", status=403)
        
    patients_count = Patient.objects.count()
    doctors_count = Doctor.objects.count()
    records_count = HealthRecord.objects.count()
    appointments_count = Appointment.objects.count()
    
    recent_users = User.objects.all().order_by('-date_joined')[:10]
    
    context = {
        'patients_count': patients_count,
        'doctors_count': doctors_count,
        'records_count': records_count,
        'appointments_count': appointments_count,
        'recent_users': recent_users
    }
    return render(request, 'admin_dashboard.html', context)


@login_required
def download_pdf_report(request, patient_id):
    # Retrieve Patient
    patient = get_object_or_404(Patient, pk=patient_id)
    
    # Security check: must be patient self, a doctor, or an admin
    if not (request.user.role == 'doctor' or request.user.is_superuser or (request.user.role == 'patient' and patient.user == request.user)):
        return HttpResponse("Unauthorized access to patient PDF summary.", status=403)
        
    # Query details
    records = HealthRecord.objects.filter(patient=patient).order_by('-recorded_date')
    alerts = HealthAlert.objects.filter(patient=patient).order_by('-created_at')
    recommendations = Recommendation.objects.filter(patient=patient).order_by('-created_at')
    
    # Create file buffer
    buffer = BytesIO()
    
    # Build PDF Document
    doc = SimpleDocTemplate(
        buffer,
        pagesize=letter,
        rightMargin=40,
        leftMargin=40,
        topMargin=40,
        bottomMargin=40
    )
    
    styles = getSampleStyleSheet()
    
    # Custom styles
    title_style = ParagraphStyle(
        'DocTitle',
        parent=styles['Heading1'],
        fontSize=24,
        textColor=colors.HexColor('#005f73'),
        spaceAfter=15
    )
    section_style = ParagraphStyle(
        'SecTitle',
        parent=styles['Heading2'],
        fontSize=14,
        textColor=colors.HexColor('#0a9396'),
        spaceBefore=12,
        spaceAfter=6
    )
    body_style = styles['Normal']
    
    story = []
    
    # Title
    story.append(Paragraph("PROACTIVE HEALTHCARE MANAGEMENT SYSTEM", title_style))
    story.append(Paragraph("<b>Preventive Clinical Summary Report</b>", styles['Normal']))
    story.append(Spacer(1, 15))
    
    # Section 1: Patient details
    story.append(Paragraph("Patient Demographics", section_style))
    patient_info = [
        [Paragraph("<b>Name:</b>", body_style), Paragraph(f"{patient.user.get_full_name() or patient.user.username}", body_style),
         Paragraph("<b>Age:</b>", body_style), Paragraph(f"{patient.age or 'N/A'}", body_style)],
        [Paragraph("<b>Gender:</b>", body_style), Paragraph(f"{patient.gender or 'N/A'}", body_style),
         Paragraph("<b>Blood Group:</b>", body_style), Paragraph(f"{patient.blood_group or 'N/A'}", body_style)],
        [Paragraph("<b>Phone:</b>", body_style), Paragraph(f"{patient.phone or 'N/A'}", body_style),
         Paragraph("<b>Risk Status:</b>", body_style), Paragraph("<b>HIGH RISK</b>" if patient.is_high_risk else "Normal Risk", body_style)],
    ]
    t_info = Table(patient_info, colWidths=[100, 150, 100, 150])
    t_info.setStyle(TableStyle([
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('VALIGN', (0,0), (-1,-1), 'MIDDLE'),
        ('BOTTOMPADDING', (0,0), (-1,-1), 4),
        ('GRID', (0,0), (-1,-1), 0.5, colors.grey),
        ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#f8f9fa')),
    ]))
    story.append(t_info)
    story.append(Spacer(1, 15))
    
    # Section 2: Health History Records
    story.append(Paragraph("Clinical Vitals History", section_style))
    rec_headers = [
        Paragraph("<b>Date</b>", body_style),
        Paragraph("<b>Blood Pressure</b>", body_style),
        Paragraph("<b>Blood Sugar</b>", body_style),
        Paragraph("<b>Weight</b>", body_style),
        Paragraph("<b>Heart Rate</b>", body_style),
        Paragraph("<b>Cholesterol</b>", body_style)
    ]
    rec_data = [rec_headers]
    
    for r in records[:15]:  # limit to last 15 for space
        rec_data.append([
            Paragraph(str(r.recorded_date), body_style),
            Paragraph(r.blood_pressure, body_style),
            Paragraph(f"{r.blood_sugar} mg/dL", body_style),
            Paragraph(f"{r.weight} kg", body_style),
            Paragraph(f"{r.heart_rate} bpm", body_style),
            Paragraph(f"{r.cholesterol} mg/dL", body_style),
        ])
        
    t_rec = Table(rec_data, colWidths=[80, 100, 80, 80, 80, 90])
    t_rec.setStyle(TableStyle([
        ('BACKGROUND', (0,0), (-1,0), colors.HexColor('#e9d8a6')),
        ('ALIGN', (0,0), (-1,-1), 'LEFT'),
        ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#ccc')),
        ('TOPPADDING', (0,0), (-1,-1), 6),
        ('BOTTOMPADDING', (0,0), (-1,-1), 6),
    ]))
    story.append(t_rec)
    story.append(Spacer(1, 15))
    
    # Section 3: Active Health Alerts
    story.append(Paragraph("Recent Health Monitoring Alerts", section_style))
    if alerts.exists():
        alert_rows = []
        for a in alerts[:5]:
            alert_rows.append([
                Paragraph(f"{a.created_at.date()}", body_style),
                Paragraph(a.alert_message, body_style)
            ])
        t_alert = Table(alert_rows, colWidths=[100, 410])
        t_alert.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#ffccd5')),
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#fff0f3')),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t_alert)
    else:
        story.append(Paragraph("No recent critical monitoring alerts triggered.", body_style))
    story.append(Spacer(1, 15))
    
    # Section 4: Doctor Recommendations
    story.append(Paragraph("Doctor Recommendations", section_style))
    if recommendations.exists():
        rec_rows = []
        for r in recommendations[:5]:
            rec_rows.append([
                Paragraph(f"<b>{r.doctor}</b> ({r.created_at.date()}):", body_style),
                Paragraph(r.message, body_style)
            ])
        t_recs = Table(rec_rows, colWidths=[150, 360])
        t_recs.setStyle(TableStyle([
            ('GRID', (0,0), (-1,-1), 0.5, colors.HexColor('#d8f3dc')),
            ('BACKGROUND', (0,0), (-1,-1), colors.HexColor('#e8f5e9')),
            ('BOTTOMPADDING', (0,0), (-1,-1), 6),
        ]))
        story.append(t_recs)
    else:
        story.append(Paragraph("No physician clinical recommendations logged.", body_style))
        
    doc.build(story)
    
    # Return response
    buffer.seek(0)
    return FileResponse(buffer, as_attachment=True, filename=f"Health_Report_{patient.user.username}.pdf")
