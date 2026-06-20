from django.contrib import admin
from django.contrib.auth.admin import UserAdmin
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
    Recommendation
)

class CustomUserAdmin(UserAdmin):
    model = User
    list_display = ['username', 'email', 'role', 'is_staff', 'is_active']
    fieldsets = UserAdmin.fieldsets + (
        ('Custom Roles', {'fields': ('role',)}),
    )
    add_fieldsets = UserAdmin.add_fieldsets + (
        ('Custom Roles', {'fields': ('role',)}),
    )

admin.site.register(User, CustomUserAdmin)
admin.site.register(Patient)
admin.site.register(Doctor)
admin.site.register(HealthRecord)
admin.site.register(MedicalReport)
admin.site.register(Appointment)
admin.site.register(Reminder)
admin.site.register(PreventiveReminder)
admin.site.register(HealthAlert)
admin.site.register(Recommendation)