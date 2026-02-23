from django.urls import path, include
from rest_framework.routers import DefaultRouter
from patients.api.views.patient import PatientViewSet

router = DefaultRouter()
router.register(r'patients', PatientViewSet, basename='patient')

urlpatterns = [
    path('', include(router.urls)),
]
