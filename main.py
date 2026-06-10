import os
import json
import logging
from pathlib import Path
from dotenv import load_dotenv
from google.auth.transport.requests import Request
from google.oauth2.credentials import Credentials
from google_auth_oauthlib.flow import InstalledAppFlow
from googleapiclient.discovery import build

# Local module imports
from src.skill_registry import initialize_skill_registry
from src.orchestrator import AgentOrchestrator

# Load environment variables
load_dotenv()

# --- SYSTEM LOGGING ---
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("agent.log", encoding='utf-8'),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger(__name__)

# Scopes for Gmail and Calendar access
SCOPES = [
    'https://www.googleapis.com/auth/gmail.modify',
    'https://www.googleapis.com/auth/calendar'
]

def get_google_credentials():
    """Retrieves Google API credentials using OAuth2."""
    root_dir = Path(__file__).parent
    token_path = root_dir / "token.json"
    creds_path = root_dir / "credentials.json"
    
    creds = None
    if token_path.exists():
        try:
            creds = Credentials.from_authorized_user_file(str(token_path), SCOPES)
        except Exception as e:
            logger.warning(f"Existing token is invalid: {e}. Re-authenticating...")

    if not creds or not creds.valid:
        if creds and creds.expired and creds.refresh_token:
            try:
                creds.refresh(Request())
            except Exception as e:
                logger.warning(f"Could not refresh token: {e}. Starting fresh flow...")
                creds = None
        
        if not creds:
            env_creds = os.environ.get("GOOGLE_CLIENT_SECRET_JSON")
            if env_creds:
                logger.info("Using credentials from GOOGLE_CLIENT_SECRET_JSON environment variable.")
                client_config = json.loads(env_creds)
                flow = InstalledAppFlow.from_client_config(client_config, SCOPES)
            elif creds_path.exists():
                logger.info(f"Using credentials from local file: {creds_path}")
                flow = InstalledAppFlow.from_client_secrets_file(str(creds_path), SCOPES)
            else:
                error_msg = "Google Client Credentials missing."
                logger.error(error_msg)
                raise FileNotFoundError(error_msg)
            
            creds = flow.run_local_server(port=0)
        
        with open(token_path, 'w', encoding='utf-8') as token_file:
            token_file.write(creds.to_json())
            
    return creds

def main():
    """
    Main entry point for the AI Agent.
    Initializes services and triggers the orchestrator.
    """
    logger.info("--- AI AGENT BOOTSTRAP ---")
    
    api_key = os.environ.get("GEMINI_API_KEY")
    if not api_key:
        logger.error("GEMINI_API_KEY environment variable is missing.")
        return

    try:
        # 1. Auth & Service Construction
        creds = get_google_credentials()
        gmail_service = build('gmail', 'v1', credentials=creds)
        calendar_service = build('calendar', 'v3', credentials=creds)
        
        # 2. Skill Initialization
        skills = initialize_skill_registry(gmail_service, calendar_service, api_key)
        
        # 3. Orchestration
        orchestrator = AgentOrchestrator(skills, gmail_service)
        
        query = os.environ.get("GMAIL_QUERY", "is:unread newer_than:2d")
        orchestrator.run(query=query)
        
        logger.info("--- AI AGENT SHUTDOWN: Execution successful ---")

    except Exception as e:
        logger.error(f"SYSTEM FATAL ERROR: {e}")

if __name__ == "__main__":
    main()
