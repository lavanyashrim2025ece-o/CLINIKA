from django.urls import path
from . import views

urlpatterns = [
    # General & Auth
    path('', views.index, name='home'),
    path('login/', views.login_view, name='login'),
    path('register/', views.register_view, name='register'),
    path('logout/', views.logout_view, name='logout'),
    
    # Dashboards
    path('dashboard/', views.dashboard, name='dashboard'),
    path('doctor-dashboard/', views.doctor_dashboard, name='doctor_dashboard'),
    path('admin-dashboard/', views.admin_dashboard, name='admin_dashboard'),
    
    # Patient Modules
    path('profile/', views.profile_view, name='profile'),
    
    # Health Records
    path('health-records/', views.health_records, name='records'),
    path('add-record/', views.add_record, name='add_record'),
    path('add-patient-record/<int:patient_id>/', views.add_patient_record, name='add_patient_record'),
    path('delete-record/<int:record_id>/', views.delete_record, name='delete_record'),
    path('feedback/', views.add_feedback, name='add_feedback'),
    
    # Medical Reports
    path('reports/', views.reports_view, name='reports'),
    path('upload-report/', views.upload_report, name='upload_report'),
    path('upload-patient-report/<int:patient_id>/', views.upload_patient_report, name='upload_patient_report'),
    path('download-report/<int:report_id>/', views.download_report, name='download_report'),
    
    # Appointments
    path('appointments/', views.appointments_view, name='appointments'),
    path('book-appointment/', views.book_appointment, name='book_appointment'),
    path('cancel-appointment/<int:appointment_id>/', views.cancel_appointment, name='cancel_appointment'),
    path('approve-appointment/<int:appointment_id>/', views.approve_appointment, name='approve_appointment'),
    
    # Reminders
    path('reminders/', views.reminders_view, name='reminders'),
    path('add-reminder/', views.add_reminder, name='add_reminder'),
    path('delete-reminder/<int:reminder_id>/', views.delete_reminder, name='delete_reminder'),
    path('add-preventive/', views.add_preventive, name='add_preventive'),
    
    # Analytics & Alerts
    path('health-monitor/', views.health_monitor, name='health_monitor'),
    path('alerts/', views.alerts_view, name='alerts'),
    
    # PDF & Reports
    path('download-pdf/<int:patient_id>/', views.download_pdf_report, name='download_pdf'),
    
    # Doctor actions
    path('patient-detail/<int:patient_id>/', views.patient_detail, name='patient_detail'),
    path('add-recommendation/<int:patient_id>/', views.add_recommendation, name='add_recommendation'),
    path('toggle-risk/<int:patient_id>/', views.toggle_risk, name='toggle_risk'),
]
