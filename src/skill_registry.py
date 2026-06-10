from src.skills.ingestion_skill import IngestionSkill
from src.skills.classification_skill import ClassificationSkill
from src.skills.participant_extraction_skill import ParticipantExtractionSkill
from src.skills.calendar_skill import CalendarSkill
from src.skills.clarification_skill import ClarificationSkill

def initialize_skill_registry(gmail_service, calendar_service, api_key: str):
    """
    Initializes and returns a registry of all available skills.
    """
    return {
        "ingestion": IngestionSkill(gmail_service),
        "classification": ClassificationSkill(api_key),
        "participants": ParticipantExtractionSkill(api_key),
        "calendar": CalendarSkill(calendar_service),
        "clarification": ClarificationSkill(gmail_service)
    }
