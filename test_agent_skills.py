import unittest
from unittest.mock import MagicMock, patch
from src.skills.classification_skill import ClassificationSkill
from src.skills.calendar_skill import CalendarSkill
from src.skills.ingestion_skill import IngestionSkill

class TestAgentSkills(unittest.TestCase):

    @patch('src.skills.classification_skill.genai.Client')
    def test_classification_skill_rules(self, mock_genai_client):
        skill = ClassificationSkill(api_key="fake")
        # Should pass rules
        result = skill.execute({"body": "Let's meet for a zoom call", "subject": "Meeting"})
        # Since keywords matched, it would try Gemini. We'll mock that.
        mock_response = MagicMock()
        mock_response.text = '{"is_meeting_invite": true, "subject": "Meeting"}'
        mock_genai_client.return_value.models.generate_content.return_value = mock_response
        
        result = skill.execute({"body": "Let's meet for a zoom call", "subject": "Meeting"})
        self.assertTrue(result["is_meeting_invite"])

    def test_classification_skill_regular(self):
        skill = ClassificationSkill(api_key="fake")
        # Should fail rules and NOT call Gemini
        result = skill.execute({"body": "Check out these shoes", "subject": "Deals"})
        self.assertFalse(result["is_meeting_invite"])

    def test_calendar_skill_conflict(self):
        mock_service = MagicMock()
        mock_service.events().list().execute.return_value = {'items': [{'summary': 'Busy'}]}
        skill = CalendarSkill(mock_service)
        
        result = skill.execute({"date": "2026-06-10", "time": "10:00"})
        self.assertEqual(result["status"], "BUSY")

    def test_calendar_skill_success(self):
        mock_service = MagicMock()
        mock_service.events().list().execute.return_value = {'items': []}
        mock_service.events().insert().execute.return_value = {'htmlLink': 'http://link'}
        skill = CalendarSkill(mock_service)
        
        result = skill.execute({"date": "2026-06-10", "time": "10:00", "participants": ["test@test.com"]})
        self.assertEqual(result["status"], "SUCCESS")

if __name__ == '__main__':
    unittest.main()
