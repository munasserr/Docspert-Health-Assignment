from celery import shared_task
from consultations.models import Consultation
from consultations.services.ai.openai_service import generate_summary_for_consultation

@shared_task
def generate_ai_summary_task(consultation_id):
    try:
        consultation = Consultation.objects.get(id=consultation_id)
        
        summary = generate_summary_for_consultation(
            symptoms=consultation.symptoms, 
            diagnosis=consultation.diagnosis
        )

        consultation.ai_summary = summary
        consultation.save()

        return f"Summary generated for consultation {consultation_id}"
    except Consultation.DoesNotExist:
        return f"Consultation {consultation_id} does not exist"
    except Exception as e:
        return f"Error generating summary: {str(e)}"
