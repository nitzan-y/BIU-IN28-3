import base64
import logging
from email.message import EmailMessage
from typing import Dict, Any

logger = logging.getLogger(__name__)

class ClarificationSkill:
    """
    Skill to handle missing information or conflicts by drafting replies.
    """
    def __init__(self, gmail_service):
        self.gmail_service = gmail_service

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Drafts a response.
        Input: {'type': 'CLARIFICATION' | 'BUSY', 'email': Dict}
        Output: {'status': 'DRAFT_CREATED'}
        """
        response_type = input_data.get("type")
        original_email = input_data.get("email")
        
        if not original_email:
            return {"status": "ERROR", "message": "Original email data missing."}

        to_email = original_email['sender']
        thread_id = original_email['threadId']
        
        content = ""
        if response_type == "CLARIFICATION":
            content = "Hi there,\n\nI noticed you wanted to meet, but I couldn't find a specific date or time in your email. Could you please let me know when you'd like to sync?\n\nBest,\nAI Assistant"
        elif response_type == "BUSY":
            content = "Hi there,\n\nThanks for the invite! Unfortunately, I'm already booked at that time. Would another time work for you?\n\nBest,\nAI Assistant"

        message = EmailMessage()
        message.set_content(content)
        message['To'] = to_email
        message['Subject'] = f"Re: {original_email['subject']}"
        
        raw_message = base64.urlsafe_b64encode(message.as_bytes()).decode()
        
        draft_body = {
            'message': {
                'threadId': thread_id,
                'raw': raw_message
            }
        }
        
        try:
            self.gmail_service.users().drafts().create(userId='me', body=draft_body).execute()
            logger.info(f"ClarificationSkill: Drafted {response_type} reply to {to_email}.")
            return {"status": "DRAFT_CREATED"}
        except Exception as e:
            logger.error(f"ClarificationSkill Error: {e}")
            return {"status": "ERROR", "error": str(e)}
