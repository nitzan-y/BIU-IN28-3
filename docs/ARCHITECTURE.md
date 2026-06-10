# System Architecture: Autonomous AI Scheduling Agent

## 1. Overview
The **Autonomous AI Scheduling Agent** is a modular, skill-based system designed to automate meeting coordination. It bridges unstructured communication (Gmail) with structured scheduling (Google Calendar) using a robust pipeline orchestrated by a central controller.

## 2. System Design: Skill-Based Architecture
The project follows a **Modular Skill-Based Architecture**, where each core capability is encapsulated within an independent "Skill" module. This design ensures:
- **Extensibility**: New capabilities (e.g., Slack integration, task management) can be added as new skills.
- **Testability**: Each skill can be unit-tested in isolation.
- **Maintainability**: Clear separation of concerns between ingestion, intelligence, and action.

### Core Skill Modules
1.  **IngestionSkill**: Connects to Gmail and fetches actionable emails based on configurable queries.
2.  **ClassificationSkill**: Implements a **Hybrid Intelligence Layer**. It first uses a fast Rule Engine (keywords) to filter spam/regular mail, then falls back to Gemini 2.0 Flash for precise intent detection.
3.  **ParticipantExtractionSkill**: Extracts attendees from headers (Sender/CC) and body text using LLM reasoning.
4.  **CalendarSkill**: Manages Google Calendar availability checks and event creation.
5.  **ClarificationSkill**: Handles the "human-in-the-loop" logic by drafting inquiry or refusal emails when data is missing or conflicts occur.

### Infrastructure & Utilities
- **AgentOrchestrator**: The central controller that manages the 5-stage pipeline and provides structured trace logging for observability.
- **Utils (Shared Logic)**: A centralized `utils.py` provides shared capabilities such as exponential backoff for API quota management, ensuring consistent error handling across all LLM-dependent skills.

## 3. Orchestration Pipeline
The `AgentOrchestrator` manages the end-to-end execution flow:

```mermaid
graph TD
    A[Gmail Ingestion] --> B{Rule Engine Filter}
    B -- No Match --> C[Skip Email]
    B -- Match --> D[Gemini Intent Analysis]
    D -- Not a Meeting --> C
    D -- Meeting Detected --> E[Extract Participants]
    E --> F{Missing Date/Time?}
    F -- Yes --> G[Draft Clarification]
    F -- No --> H{Calendar Conflict?}
    H -- Yes --> I[Draft Busy Reply]
    H -- No --> J[Schedule Event]
    G --> K[Mark Processed]
    I --> K
    J --> K
```

## 4. Observability & Traceability
To ensure production-grade reliability, the system implements **Trace Logging**. Every email processed generates a structured log entry detailing the outcome of each pipeline step:
- `Step 1 - Ingestion: SUCCESS`
- `Step 2 - Classification: MEETING_DETECTED`
- `Step 3 - Participants: 2 FOUND`
- `Step 4 - Calendar: SUCCESS (Event Scheduled)`

This traceability allows for rapid debugging and performance monitoring of the autonomous decisions.

## 5. Decision Rationale
- **Why Hybrid Classification?** To save API tokens and reduce latency. Deterministic rules handle 80% of non-scheduling mail instantly.
- **Why Gemini 2.0 Flash?** For its high-speed inference and exceptional performance in structured JSON extraction.
- **Why Skill-Based Architecture?** To ensure the system is modular, testable, and production-ready, allowing for independent scaling of capabilities.
- **Why UV?** For lightning-fast, reproducible dependency management and environment isolation.
