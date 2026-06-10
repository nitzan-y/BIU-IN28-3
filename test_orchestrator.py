import unittest
from unittest.mock import MagicMock, patch
from src.orchestrator import AgentOrchestrator

class TestOrchestrator(unittest.TestCase):

    def setUp(self):
        self.mock_skills = {
            "ingestion": MagicMock(),
            "classification": MagicMock(),
            "participants": MagicMock(),
            "calendar": MagicMock(),
            "clarification": MagicMock()
        }
        self.mock_gmail = MagicMock()
        self.orchestrator = AgentOrchestrator(self.mock_skills, self.mock_gmail)

    def test_pipeline_success_flow(self):
        """Tests the happy path: ingestion -> meeting -> participants -> scheduled."""
        # Setup mocks
        self.mock_skills["ingestion"].execute.return_value = {
            "emails": [{
                "id": "123", "threadId": "T1", "subject": "Test", 
                "sender": "user@test.com", "body": "Meet at 3",
                "metadata_participants": ["user@test.com"]
            }]
        }
        self.mock_skills["classification"].execute.return_value = {
            "is_meeting_invite": True,
            "extracted_data": {"date": "2026-06-10", "time": "15:00", "subject": "Test"}
        }
        self.mock_skills["participants"].execute.return_value = {"participants": ["user@test.com"]}
        self.mock_skills["calendar"].execute.return_value = {"status": "SUCCESS"}

        # Run
        self.orchestrator.run()

        # Verify
        self.mock_skills["calendar"].execute.assert_called_once()
        self.mock_gmail.users().messages().modify.assert_called_once()

    def test_pipeline_missing_data_flow(self):
        """Tests the flow when date/time is missing -> triggers clarification."""
        self.mock_skills["ingestion"].execute.return_value = {
            "emails": [{
                "id": "123", "threadId": "T1", "subject": "Test", 
                "sender": "user@test.com", "body": "Meet soon",
                "metadata_participants": ["user@test.com"]
            }]
        }
        self.mock_skills["classification"].execute.return_value = {
            "is_meeting_invite": True,
            "extracted_data": {"date": None, "time": "15:00"}
        }

        self.orchestrator.run()

        self.mock_skills["clarification"].execute.assert_called_with({
            "type": "CLARIFICATION", "email": self.mock_skills["ingestion"].execute.return_value["emails"][0]
        })
        self.mock_skills["calendar"].execute.assert_not_called()

    def test_pipeline_busy_flow(self):
        """Tests the flow when calendar is busy -> triggers refusal."""
        self.mock_skills["ingestion"].execute.return_value = {
            "emails": [{
                "id": "123", "threadId": "T1", "subject": "Test", 
                "sender": "user@test.com", "body": "Meet at 3",
                "metadata_participants": ["user@test.com"]
            }]
        }
        self.mock_skills["classification"].execute.return_value = {
            "is_meeting_invite": True,
            "extracted_data": {"date": "2026-06-10", "time": "15:00"}
        }
        self.mock_skills["calendar"].execute.return_value = {"status": "BUSY"}

        self.orchestrator.run()

        self.mock_skills["clarification"].execute.assert_called_with({
            "type": "BUSY", "email": self.mock_skills["ingestion"].execute.return_value["emails"][0]
        })

if __name__ == '__main__':
    unittest.main()
