import logging
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional

logger = logging.getLogger(__name__)

class CalendarSkill:
    """
    Skill to manage Google Calendar operations.
    """
    def __init__(self, calendar_service):
        self.calendar_service = calendar_service

    def _check_conflict(self, date_str: str, time_str: str) -> bool:
        start_time = datetime.fromisoformat(f"{date_str}T{time_str}:00")
        end_time = start_time + timedelta(hours=1)
        
        events_result = self.calendar_service.events().list(
            calendarId='primary',
            timeMin=start_time.isoformat() + 'Z',
            timeMax=end_time.isoformat() + 'Z',
            singleEvents=True
        ).execute()
        
        events = events_result.get('items', [])
        return len(events) > 0

    def execute(self, input_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Validates availability and creates an event.
        Input: {'date': str, 'time': str, 'subject': str, 'location': str, 'participants': List[str]}
        Output: {'status': str, 'event_link': str}
        """
        date_str = input_data.get("date")
        time_str = input_data.get("time")
        subject = input_data.get("subject", "Meeting")
        location = input_data.get("location", "Online/TBD")
        participants = input_data.get("participants", [])

        if not date_str or not time_str:
            return {"status": "MISSING_DATA"}

        logger.info(f"CalendarSkill: Checking availability for {date_str} {time_str}")
        if self._check_conflict(date_str, time_str):
            logger.info("CalendarSkill: Conflict detected.")
            return {"status": "BUSY"}

        # Create Event
        start_time = f"{date_str}T{time_str}:00"
        end_time = (datetime.fromisoformat(start_time) + timedelta(hours=1)).isoformat()
        
        attendees = []
        for p in participants:
            if "@" in p:
                email = p.split('<')[-1].split('>')[0].strip()
                attendees.append({'email': email})
        
        event_body = {
            'summary': subject,
            'location': location,
            'description': 'Scheduled autonomously by AI Agent.',
            'start': {'dateTime': start_time + 'Z', 'timeZone': 'UTC'},
            'end': {'dateTime': end_time + 'Z', 'timeZone': 'UTC'},
            'attendees': attendees
        }
        
        try:
            event = self.calendar_service.events().insert(calendarId='primary', body=event_body).execute()
            logger.info(f"CalendarSkill: Event created. Link: {event.get('htmlLink')}")
            return {"status": "SUCCESS", "event_link": event.get('htmlLink')}
        except Exception as e:
            logger.error(f"CalendarSkill Error: {e}")
            return {"status": "ERROR", "error": str(e)}
