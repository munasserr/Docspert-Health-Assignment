from rest_framework import serializers
from consultations.models import Consultation
from patients.models import Patient
from patients.api.serializers.patient import PatientSerializer

class ConsultationSerializer(serializers.ModelSerializer):
    patient_id = serializers.PrimaryKeyRelatedField(
        queryset=Patient.objects.all(),
        source='patient',
        write_only=True
    )
    patient = PatientSerializer(read_only=True)

    class Meta:
        model = Consultation
        fields = ['id', 'patient', 'patient_id', 'symptoms', 'diagnosis', 'created_at', 'ai_summary']
        read_only_fields = ['created_at', 'ai_summary']
