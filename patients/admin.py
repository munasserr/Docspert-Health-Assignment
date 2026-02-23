from django.contrib import admin
from patients.models import Patient


@admin.register(Patient)
class PatientAdmin(admin.ModelAdmin):
    list_display = ('id', 'full_name', 'email', 'date_of_birth')
    list_display_links = ('id', 'full_name')
    search_fields = ('full_name', 'email')
    ordering = ('-id',)
    readonly_fields = ('id',)
    fieldsets = (
        ('Personal Information', {
            'fields': ('id', 'full_name', 'date_of_birth', 'email'),
        }),
    )
