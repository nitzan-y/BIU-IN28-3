import logging
import os
from typing import Dict, Any, List

logger = logging.getLogger(__name__)

class AgentOrchestrator:
    """
    Production-grade orchestrator that manages the end-to-end AI Agent pipeline.
    Responsible for skill integration, data routing, and execution traceability.
    """

    def __init__(self, skills: Dict[str, Any], gmail_service: Any):
        self.skills = skills
        self.gmail_service = gmail_service

    def _mark_as_processed(self, msg_id: str):
        """Marks an email as read and archives it in Gmail."""
        try:
            self.gmail_service.users().messages().modify(
                userId='me',
                id=msg_id,
                body={'removeLabelIds': ['UNREAD', 'INBOX']}
            ).execute()
            logger.info(f"Trace - State Change: Message {msg_id} marked as read/archived.")
        except Exception as e:
            logger.error(f"Trace - Error: Failed to mark message {msg_id} as processed: {e}")

    def run(self, query: str = "is:unread newer_than:2d"):
        """
        Executes the full agent pipeline.
        """
        logger.info("--- ORCHESTRATOR START: Processing Pipeline ---")
        
        # Step 1: Ingestion
        try:
            ingestion_result = self.skills["ingestion"].execute({"query": query})
            emails = ingestion_result.get("emails", [])
            logger.info(f"Step 1 - Ingestion: SUCCESS ({len(emails)} emails found)")
        except Exception as e:
            logger.error(f"Step 1 - Ingestion: FAILED - {e}")
            return

        for email in emails:
            msg_id = email['id']
            subject = email['subject']
            sender = email['sender']
            
            logger.info(f"\nPROCESSING EMAIL_ID: {msg_id}")
            logger.info(f"Subject: {subject} | From: {sender}")

            try:
                # Step 2: Classification
                class_result = self.skills["classification"].execute({
                    "body": email["body"], 
                    "subject": subject
                })
                
                if not class_result.get("is_meeting_invite"):
                    logger.info("Step 2 - Classification: REGULAR_EMAIL (Filtered)")
                    continue
                
                logger.info("Step 2 - Classification: MEETING_DETECTED")
                extracted_data = class_result.get("extracted_data", {})

                # Step 3: Participant Extraction
                part_result = self.skills["participants"].execute({
                    "body": email["body"], 
                    "metadata_participants": email["metadata_participants"]
                })
                participants = part_result.get("participants", [])
                logger.info(f"Step 3 - Participants: {len(participants)} FOUND")

                # Step 4: Decision (Calendar OR Clarification)
                if not extracted_data.get("date") or not extracted_data.get("time"):
                    logger.warning("Step 4 - Decision: MISSING_DATA (Triggering Clarification)")
                    self.skills["clarification"].execute({
                        "type": "CLARIFICATION", 
                        "email": email
                    })
                    self._mark_as_processed(msg_id)
                    continue

                # Calendar Availability & Event Creation
                calendar_input = {
                    "date": extracted_data["date"],
                    "time": extracted_data["time"],
                    "subject": extracted_data.get("subject", subject),
                    "location": extracted_data.get("location"),
                    "participants": participants
                }
                
                cal_result = self.skills["calendar"].execute(calendar_input)
                status = cal_result.get("status")

                if status == "SUCCESS":
                    logger.info("Step 4 - Calendar: SUCCESS (Event Scheduled)")
                    self._mark_as_processed(msg_id)
                elif status == "BUSY":
                    logger.info("Step 4 - Calendar: BUSY (Drafting Refusal)")
                    self.skills["clarification"].execute({
                        "type": "BUSY", 
                        "email": email
                    })
                    self._mark_as_processed(msg_id)
                else:
                    reason = cal_result.get("error", "Unknown error")
                    logger.error(f"Step 4 - Calendar: FAILED ({reason})")

            except Exception as e:
                logger.error(f"PIPELINE ERROR for {msg_id}: {e}")

        logger.info("\n--- ORCHESTRATOR COMPLETE: Pipeline session finished ---")
