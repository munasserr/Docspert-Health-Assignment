from rest_framework import viewsets, status
from rest_framework.decorators import action
from rest_framework.response import Response
from rest_framework.permissions import IsAuthenticated
from rest_framework.throttling import UserRateThrottle
from django_filters.rest_framework import DjangoFilterBackend
from core.pagination import StandardResultsPagination
from consultations.models import Consultation
from consultations.api.serializers.consultation import ConsultationSerializer
from consultations.tasks import generate_ai_summary_task


class ConsultationViewSet(viewsets.ModelViewSet):
    queryset = Consultation.objects.select_related('patient').order_by('-created_at')
    serializer_class = ConsultationSerializer
    permission_classes = [IsAuthenticated]
    pagination_class = StandardResultsPagination
    filter_backends = [DjangoFilterBackend]
    filterset_fields = ['patient']
    throttle_classes = [UserRateThrottle]

    @action(detail=True, methods=['post'], url_path='generate-summary')
    def generate_summary(self, request, pk=None):
        consultation = self.get_object()

        if consultation.ai_summary:
            return Response(
                {'detail': 'A summary already exists for this consultation.'},
                status=status.HTTP_409_CONFLICT,
            )

        generate_ai_summary_task.delay(consultation.id)
        serializer = self.get_serializer(consultation)
        return Response(serializer.data, status=status.HTTP_202_ACCEPTED)
