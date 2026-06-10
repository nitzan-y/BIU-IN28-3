import time
import logging
import json
from typing import Any, Callable, Dict, Optional

logger = logging.getLogger(__name__)

def call_gemini_with_retry(
    client: Any,
    model: str,
    contents: str,
    config: Any,
    max_retries: int = 3
) -> Optional[Any]:
    """
    Utility function to call Gemini API with exponential backoff for 429 errors.
    """
    for attempt in range(max_retries):
        try:
            response = client.models.generate_content(
                model=model,
                contents=contents,
                config=config
            )
            return response
        except Exception as e:
            error_msg = str(e)
            if "429" in error_msg or "quota" in error_msg.lower():
                if attempt < max_retries - 1:
                    wait_time = (2 ** attempt) * 5
                    logger.warning(f"Gemini API Quota exceeded. Retrying in {wait_time}s (Attempt {attempt + 1}/{max_retries})...")
                    time.sleep(wait_time)
                else:
                    logger.error("Max retries reached for Gemini quota.")
                    raise e
            else:
                logger.error(f"Gemini API error: {e}")
                raise e
    return None
