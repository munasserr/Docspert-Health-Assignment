from django.contrib import admin
from consultations.models import Consultation


@admin.register(Consultation)
class ConsultationAdmin(admin.ModelAdmin):
    list_display = ('id', 'patient', 'created_at', 'has_diagnosis', 'has_ai_summary')
    list_display_links = ('id', 'patient')
    list_filter = ('patient', 'created_at')
    search_fields = ('patient__full_name', 'patient__email', 'symptoms', 'diagnosis')
    ordering = ('-created_at',)
    readonly_fields = ('id', 'created_at', 'ai_summary')
    fieldsets = (
        ('Consultation Details', {
            'fields': ('id', 'patient', 'created_at'),
        }),
        ('Clinical Data', {
            'fields': ('symptoms', 'diagnosis'),
        }),
        ('AI Summary', {
            'fields': ('ai_summary',),
            'classes': ('collapse',),
        }),
    )

    @admin.display(boolean=True, description='Diagnosis')
    def has_diagnosis(self, obj):
        return bool(obj.diagnosis)

    @admin.display(boolean=True, description='AI Summary')
    def has_ai_summary(self, obj):
        return bool(obj.ai_summary)
