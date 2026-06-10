import json
import logging
import time
from typing import Dict, Any, List
from google import genai
from google.genai import types

from src.utils import call_gemini_with_retry

logger = logging.getLogger(__name__)

class ParticipantExtractionSkill:
    """
    Skill to extract participants from email headers and body.
    """
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Extracts participants.
        Input: {'body': str, 'metadata_participants': List[str]}
        Output: {'participants': List[str]}
        """
        body = input_data.get("body", "")
        metadata_participants = input_data.get("metadata_participants", [])
        
        logger.info("ParticipantExtractionSkill: Extracting participants from body via LLM.")
        
        system_instruction = f"""
        Extract all names or email addresses of people mentioned in the email body as meeting participants.
        EXISTING PARTICIPANTS FROM HEADERS: {metadata_participants}
        
        Respond ONLY with a JSON array of strings.
        """
        
        try:
            response = call_gemini_with_retry(
                client=self.client,
                model="gemini-2.0-flash",
                contents=body,
                config=types.GenerateContentConfig(
                    system_instruction=system_instruction,
                    response_mime_type="application/json"
                )
            )
            if response:
                body_participants = json.loads(response.text)
                
                # Combine and deduplicate
                all_participants = list(set(metadata_participants + body_participants))
                return {"participants": all_participants}
        except Exception as e:
            logger.error(f"ParticipantExtractionSkill Error: {e}")
            return {"participants": metadata_participants}
        
        return {"participants": metadata_participants}
