from openai import OpenAI, OpenAIError
from django.conf import settings

SYSTEM_PROMPT = """You are a clinical documentation assistant embedded within a medical consultation platform.

Your role is to analyze the information from a patient consultation and produce a well-structured, professional summary that a physician or medical records team can immediately use.

The summary must follow this exact structure:

**Clinical Consultation Summary**

**Presenting Symptoms:**
A concise, clinical restatement of the patient's reported symptoms.

**Assessment:**
An interpretation of the symptoms in a clinical context. If a diagnosis is provided, incorporate it here with appropriate medical framing. If no diagnosis is given, describe the clinical impression based on symptoms alone.

**Recommended Next Steps:**
Suggest logical follow-up actions based on the available information. This can include further investigations, referrals, or management strategies.

**Summary:**
One to two sentences capturing the overall clinical picture.

Guidelines:
- Write in a professional, third-person clinical tone.
- Do not fabricate lab values, medications, or specific findings not mentioned in the input.
- Keep the output focused, relevant, and free of filler language.
- If information is limited, acknowledge that and work with what is available.
"""


def build_user_message(symptoms, diagnosis):
    lines = [f"Presenting Symptoms: {symptoms}"]
    if diagnosis:
        lines.append(f"Physician Diagnosis: {diagnosis}")
    else:
        lines.append("Physician Diagnosis: Not yet provided.")
    return "\n".join(lines)


def get_mock_summary(symptoms, diagnosis):
    base = "**Clinical Consultation Summary**\n\n"
    base += f"**Presenting Symptoms:**\nThe patient presents with the following reported symptoms: {symptoms}.\n\n"
    if diagnosis:
        base += f"**Assessment:**\nBased on the clinical presentation, the physician has established a preliminary diagnosis of: {diagnosis}.\n\n"
    else:
        base += "**Assessment:**\nNo formal diagnosis has been documented at this stage. Further evaluation is recommended.\n\n"
    base += "**Recommended Next Steps:**\nA follow-up appointment should be scheduled to review test results and adjust the management plan accordingly.\n\n"
    base += "**Summary:**\nThe patient was seen and assessed. Documentation is pending further clinical workup."
    return base


def generate_summary_for_consultation(symptoms, diagnosis):
    api_key = settings.OPENAI_API_KEY

    if not api_key or api_key == 'your_openai_api_key_here':
        return get_mock_summary(symptoms, diagnosis)

    client = OpenAI(api_key=api_key)

    try:
        response = client.chat.completions.create(
            model="gpt-4o-mini",
            messages=[
                {
                    "role": "system",
                    "content": SYSTEM_PROMPT,
                },
                {
                    "role": "user",
                    "content": build_user_message(symptoms, diagnosis),
                },
            ],
            temperature=0.4,
            max_tokens=600,
            top_p=0.9,
        )
        return response.choices[0].message.content.strip()
    except OpenAIError:
        return get_mock_summary(symptoms, diagnosis)
