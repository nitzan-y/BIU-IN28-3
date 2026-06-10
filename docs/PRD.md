# Product Requirements Document (PRD)

## 1. PRODUCT OVERVIEW
The **AI Autonomous Agent** is a sophisticated productivity tool designed to automate the management of meeting requests received via email. By integrating the **Gmail API**, **Google Calendar API**, and **Gemini LLM**, the agent performs the following lifecycle:
- **Scan:** Periodically checks for recent unread emails in the user's Gmail inbox.
- **Rule Engine:** Executes a keyword-based filter to distinguish between scheduling-related emails and regular emails before invoking the LLM.
- **Evaluate:** Utilizes Gemini to analyze the intent and extract structured meeting details, including participants.
- **Validate:** Cross-references identified meeting times with the user's Google Calendar availability.
- **Action:** Autonomously responds to confirm, decline, or request clarification, and schedules confirmed events with attendees directly into the calendar.

## 2. CORE LOGIC & JSON SCHEMA
To ensure reliable integration between the LLM analysis and the automation logic, the agent enforces a strict JSON response format from Gemini.

```json
{
  "is_meeting_invite": boolean,
  "subject": "string or null",
  "date": "YYYY-MM-DD or null",
  "time": "HH:MM" or null,
  "location": "string or null",
  "participants": ["string"]
}
```

### Field Definitions:
- `is_meeting_invite`: `true` if the email contains a clear request for a meeting, `false` otherwise.
- `subject`: A concise descriptive title for the meeting.
- `date`: The requested date in ISO 8601 format.
- `time`: The requested start time in 24-hour format.
- `location`: The physical address or digital link (e.g., Zoom/Meet) if provided.
- `participants`: A list of names or email addresses identified as attendees.

## 3. HYBRID CLASSIFICATION LAYER
To optimize performance and comply with hybrid-logic requirements:
1. **Rule Engine:** Scans email content for `MEETING_KEYWORDS` (e.g., "meeting", "zoom", "פגישה").
2. **LLM Logic:** Gemini is only invoked if the Rule Engine identifies a potential meeting intent.
3. **Regular Emails:** Emails failing the keyword check are classified as "Regular" and skipped, saving API quota.

## 4. EDGE CASES & CLARIFICATION WORKFLOW
The agent handles incomplete data through an autonomous Clarification Workflow.

**Missing Metadata Protocol:**
- If any critical field (`date` or `time`) is `null` but `is_meeting_invite` is `true`, the agent will:
    1. Trigger a **Clarification Workflow**.
    2. Autonomously draft and send a polite clarification email asking for the missing details.
- **Conflict Management:** If the requested slot is already occupied in Google Calendar, the agent sends a refusal email suggesting a follow-up.

## 5. SECURITY CONSTRAINTS
- **Credential Isolation:** `credentials.json` and `token.json` are managed locally or via environment variables.
- **Repository Safety:** Sensitive files are excluded via `.gitignore`.
