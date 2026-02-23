from rest_framework import viewsets
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import UserRateThrottle
from core.pagination import StandardResultsPagination
from patients.models import Patient
from patients.api.serializers.patient import PatientSerializer


class PatientViewSet(viewsets.ModelViewSet):
    queryset = Patient.objects.all().order_by('-id')
    serializer_class = PatientSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination
    throttle_classes = [UserRateThrottle]
