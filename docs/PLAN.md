# Technical Development Plan

## PHASE 1 - INGESTION (GMAIL API)
The goal of this phase is to establish a high-efficiency connection to the user's inbox.
- **Improved Query:** Utilize `gmail_service.users().messages().list` with the query `q='is:unread newer_than:2d'`. This focuses the agent on recent, actionable items. The time range is configurable via environment variables.
- **Metadata Extraction:** Extract `From`, `CC`, `Subject`, and `Body`. Capture the sender's email address and any CC'd addresses to seed the `participants` list.

## PHASE 2 - HYBRID INTELLIGENCE (RULE ENGINE + GEMINI LLM)
This phase transforms raw email text into structured data using a tiered approach.
- **Tier 1: Rule Engine:** A deterministic keyword-based filter (`MEETING_KEYWORDS`) checks for scheduling intent.
    - **IF** keywords match -> Proceed to Tier 2.
    - **ELSE** -> Classify as "Regular Email", log decision, and exit workflow for this item.
- **Tier 2: Gemini Analysis:** Invoke `gemini-2.0-flash` to extract structured JSON.
- **Schema Enforcement:** 
  ```json
  {
    "is_meeting_invite": boolean,
    "subject": string | null,
    "date": "YYYY-MM-DD" | null,
    "time": "HH:MM" | null,
    "location": string | null,
    "participants": ["string"]
  }
  ```
- **Engineering Note:** Gemini is instructed to find participant names or email addresses within the body, which are then combined with the sender and CC metadata.

## PHASE 3 - VALIDATION & ACTION (CALENDAR API)
- **Availability Lookup:** Query `calendar_service.events().list` for the requested 1-hour slot.
- **Conditional Logic Branches:**
  - **Branch: SLOT IS FREE** -> Execute `calendar_service.events().insert`. **NEW:** Include the `participants` list as `attendees` in the calendar payload.
  - **Branch: SLOT IS BUSY** -> Autonomously draft a polite refusal email via Gmail API.
  - **Branch: FIELD IS NULL (Date/Time)** -> Trigger the **Clarification Workflow**. Draft an inquiry email asking for missing details.

## PHASE 4 - RESEARCH & UX PERFORMANCE
- **System State Logging:** Track the transition through the Rule Engine and LLM phases. Log why an email was classified as "Regular" (keyword mismatch) vs. "Meeting" (LLM verdict).
- **Latency Analysis:** Monitor the time saved by the Rule Engine bypassing the LLM for non-scheduling emails.
- **Dashboard Synchronization:** Update the interactive dashboard to visualize the Rule Engine step and display participant data.
