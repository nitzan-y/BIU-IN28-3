import json
import logging
import time
from datetime import datetime
from typing import Dict, Any, List
from google import genai
from google.genai import types

from src.utils import call_gemini_with_retry

logger = logging.getLogger(__name__)

MEETING_KEYWORDS = [
    "meeting", "schedule", "invite", "call", "zoom", "google meet", "appointment",
    "discussion", "sync", "calendar", "availability", "פגישה", "זום", "לקבוע",
    "פנוי", "שיחה", "פנויה", "meeting request"
]

class ClassificationSkill:
    """
    Skill to classify emails as meeting invites or regular emails.
    Uses a hybrid approach: Rule Engine + LLM.
    """
    def __init__(self, api_key: str):
        self.client = genai.Client(api_key=api_key)

    def _rule_based_check(self, text: str) -> bool:
        text_lower = text.lower()
        return any(keyword.lower() in text_lower for keyword in MEETING_KEYWORDS)

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Classifies email intent.
        Input: {'body': str, 'subject': str}
        Output: {'is_meeting_invite': bool, 'extracted_data': dict}
        """
        body = input_data.get("body", "")
        subject = input_data.get("subject", "")
        combined_text = subject + " " + body
        
        # Tier 1: Rule Engine
        if not self._rule_based_check(combined_text):
            logger.info("ClassificationSkill: Rule Engine classified as Regular Email.")
            return {"is_meeting_invite": False}
        
        logger.info("ClassificationSkill: Keywords detected. Invoking Gemini LLM.")
        
        # Tier 2: LLM Fallback
        current_date = datetime.now().strftime("%Y-%m-%d")
        system_instruction = f"""
        Analyze the email text and extract meeting intents.
        TODAY'S DATE: {current_date}
        
        REQUIREMENTS:
        1. Respond ONLY with valid JSON.
        2. Set "is_meeting_invite" to true if it's a scheduling request.
        3. Extract subject, date (YYYY-MM-DD), time (HH:MM), location. Use null for missing.
        
        JSON SCHEMA:
        {{
          "is_meeting_invite": boolean,
          "subject": string or null,
          "date": string or null,
          "time": string or null,
          "location": string or null
        }}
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
                intel = json.loads(response.text)
                return {
                    "is_meeting_invite": intel.get("is_meeting_invite", False),
                    "extracted_data": intel
                }
        except Exception as e:
            logger.error(f"ClassificationSkill Error: {e}")
            return {"is_meeting_invite": False, "error": str(e)}
        
        return {"is_meeting_invite": False}
