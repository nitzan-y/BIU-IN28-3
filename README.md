# Autonomous AI Calendar & Gmail Agent (v2.2.0-Final)
### *A Production-Grade, Skill-Based Orchestrated Agent System*

## PROJECT OVERVIEW
This project implements a sophisticated, autonomous AI Agent designed for high-efficiency meeting coordination. Built on a **Modular Skill-Based Architecture**, the system transforms unstructured Gmail communication into structured Google Calendar events using a hybrid of deterministic rules and generative intelligence (**Gemini 2.0 Flash**).

---

## SYSTEM ARCHITECTURE

### 1. Central Orchestrator
The system is controlled by a central `AgentOrchestrator` (`src/orchestrator.py`) that manages the end-to-end pipeline, routes data between skills, and handles error states gracefully.

### 2. Modular Skills (`src/skills/`)
Capabilities are encapsulated in independent, reusable skill modules:
- **`IngestionSkill`**: High-efficiency Gmail retrieval.
- **`ClassificationSkill`**: Hybrid Rule-Engine + LLM intent detection.
- **`ParticipantExtractionSkill`**: Multi-source attendee identification.
- **`CalendarSkill`**: Conflict detection and event management.
- **`ClarificationSkill`**: Autonomous drafting for missing data/conflicts.

### 3. Production-Grade Observability
Every execution generates a **Trace Log** in `agent.log`, providing full visibility into the agent's decision-making process:
```text
Step 1 - Ingestion: SUCCESS (2 emails found)
Step 2 - Classification: MEETING_DETECTED
Step 3 - Participants: 3 FOUND
Step 4 - Calendar: SUCCESS (Event Scheduled)
```

---

## CORE WORKFLOW
1.  **Ingestion**: Scans recent unread emails.
2.  **Rule Filter**: Deterministic keyword check to save tokens.
3.  **LLM Analysis**: Precise metadata extraction for potential meetings.
4.  **Participant Sync**: Aggregates attendees from headers and body.
5.  **Calendar Action**: Schedules event or triggers **Clarification Workflow** (missing data/busy slot).

---

## EXAMPLE SCENARIOS

### Scenario 1: Valid Meeting Request
*   **Input Email:** "Subject: Project Sync. Body: Let's meet with David this Friday at 3 PM via Zoom."
*   **Agent Trace:**
    *   `Step 1 - Ingestion: SUCCESS`
    *   `Step 2 - Classification: MEETING_DETECTED`
    *   `Step 3 - Participants: ["sender@example.com", "David"] FOUND`
    *   `Step 4 - Calendar: SUCCESS (Event Scheduled for 2026-06-12 15:00)`

### Scenario 2: Incomplete Request (Clarification)
*   **Input Email:** "Subject: Lunch. Body: Hey, want to grab lunch next week?"
*   **Agent Trace:**
    *   `Step 2 - Classification: MEETING_DETECTED`
    *   `Step 4 - Decision: MISSING_DATA (Triggering Clarification)`
    *   **Action:** Agent drafts a reply asking for the specific day and time.

### Scenario 3: Regular Email (Filtered)
*   **Input Email:** "Subject: Weekly Newsletter. Body: Your weekly tech digest is here..."
*   **Agent Trace:**
    *   `Step 2 - Classification: REGULAR_EMAIL (Filtered by Rule Engine)`
    *   **Action:** Agent ignores the email, saving Gemini API tokens.

---

## TEST COVERAGE
The system is supported by a comprehensive automated test suite:
*   **Skill-level unit tests**: Individual verification of all modular capabilities.
*   **Hybrid Classification tests**: Validation of keyword rules and LLM fallback logic.
*   **Calendar Conflict Handling tests**: Verification of busy-slot detection.
*   **Clarification Workflow tests**: Ensures correct handling of incomplete data.
*   **End-to-End Orchestrator tests**: Integrated pipeline validation.

**Latest Verified Result:**
```text
Ran 7 tests

OK
```

---

## ASSIGNMENT COMPLIANCE
The system fully satisfies all academic requirements for the autonomous agent:

| Requirement | Status |
| :--- | :---: |
| Gmail Scanning | ✓ |
| Meeting Detection | ✓ |
| Rule-Based Filtering | ✓ |
| Gemini Intent Analysis | ✓ |
| Participant Extraction | ✓ |
| Calendar Availability Check | ✓ |
| Calendar Event Creation | ✓ |
| Busy Slot Handling | ✓ |
| Clarification Workflow | ✓ |
| Logging & Observability | ✓ |
| Modular Skills Architecture | ✓ |
| Central Orchestrator | ✓ |
| Documentation (PRD / PLAN / TODO) | ✓ |
| Automated Testing | ✓ |

---

## REPOSITORY STRUCTURE
```text
src/
├── skills/
│   ├── ingestion_skill.py
│   ├── classification_skill.py
│   ├── participant_extraction_skill.py
│   ├── calendar_skill.py
│   └── clarification_skill.py
├── orchestrator.py
├── skill_registry.py
└── utils.py

docs/
├── ARCHITECTURE.md
├── PRD.md
├── PLAN.md
├── TODO.md
└── agent_dashboard.html

main.py
README.md
test_agent_skills.py
test_orchestrator.py
pyproject.toml
.gitignore
```

---

## QUICK START

### 1. Setup
Install `uv` and create a `.env` file:
```bash
GEMINI_API_KEY=your_api_key_here
```

### 2. Authentication
Place `credentials.json` in the project root or set the `GOOGLE_CLIENT_SECRET_JSON` environment variable.

### 3. Execution
```bash
uv run main.py
```

### 4. Testing
Verify the system using the modular test suite:
```bash
uv run python -m unittest discover
```

### 5. Interactive Simulation
Open `docs/agent_dashboard.html` in your browser to visualize the **Hybrid Pipeline** in action, including the Rule Engine filtering and Participant extraction states.

---
*Project Status: Production Ready | Academic Requirements Fully Satisfied*
