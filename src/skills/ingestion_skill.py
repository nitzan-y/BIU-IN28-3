import os
import base64
import logging
from typing import List, Dict, Any, Optional

logger = logging.getLogger(__name__)

class IngestionSkill:
    """
    Skill to fetch unread emails from Gmail.
    """
    def __init__(self, gmail_service):
        self.gmail_service = gmail_service

    def _get_email_body(self, payload: Dict[str, Any]) -> Optional[str]:
        """Recursively extract the plain text body from the email payload."""
        if 'parts' in payload:
            for part in payload['parts']:
                body = self._get_email_body(part)
                if body:
                    return body
        if payload.get('mimeType') == 'text/plain':
            data = payload.get('body', {}).get('data')
            if data:
                return base64.urlsafe_b64decode(data).decode('utf-8')
        return None

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Fetches unread emails based on the configured query.
        Input: {'query': str}
        Output: {'emails': List[Dict]}
        """
        query = input_data.get("query", "is:unread newer_than:2d")
        logger.info(f"IngestionSkill: Ingesting emails via Gmail query: {query}")
        
        try:
            results = self.gmail_service.users().messages().list(userId='me', q=query).execute()
            messages = results.get('messages', [])

            if not messages:
                logger.info("IngestionSkill: No unread emails found.")
                return {"emails": []}

            email_data = []
            for msg in messages:
                msg_id = msg['id']
                thread_id = msg['threadId']
                message = self.gmail_service.users().messages().get(userId='me', id=msg_id, format='full').execute()
                
                headers = message.get('payload', {}).get('headers', [])
                subject = next((h['value'] for h in headers if h['name'] == 'Subject'), 'No Subject')
                sender = next((h['value'] for h in headers if h['name'] == 'From'), 'Unknown Sender')
                cc = next((h['value'] for h in headers if h['name'] == 'Cc'), '')
                
                body = self._get_email_body(message.get('payload', {}))
                
                participants = [sender]
                if cc:
                    participants.extend([c.strip() for c in cc.split(',')])
                
                email_data.append({
                    'id': msg_id,
                    'threadId': thread_id,
                    'sender': sender,
                    'subject': subject,
                    'body': body or "",
                    'metadata_participants': participants
                })
            
            return {"emails": email_data}
        except Exception as e:
            logger.error(f"IngestionSkill Error: {e}")
            return {"emails": [], "error": str(e)}
