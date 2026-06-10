# Project Roadmap & Task List

## ✅ COMPLETED MILESTONES (Current Version)
- [x] **Phase 1: Ingestion** - Gmail API integration with optimized unread filtering.
- [x] **Phase 2: Intelligence** - Gemini 2.0-Flash intent parsing with strict JSON schema.
- [x] **Phase 3: Validation** - Google Calendar conflict resolution and autonomous scheduling.
- [x] **Phase 4: Research & Logging** - persistent `agent.log` for audit trails and UX analysis.
- [x] **UX Simulator** - Interactive state-machine dashboard (`agent_dashboard.html`).

## 🚀 FUTURE TECHNICAL ENHANCEMENTS
- [ ] **Advanced RAG Integration**: Implement a local vector database (e.g., ChromaDB) to store user preferences and past meeting contexts for more personalized responses.
- [ ] **Multi-Model Fallback**: Implement logic to switch between `gemini-2.0-flash` and `gemini-1.5-pro` if intent parsing fails or requires deeper reasoning.
- [ ] **Dynamic Time-Zone Handling**: Automate timezone detection for international meeting requests using the sender's metadata.
- [ ] **Attachment Analysis**: Enable Gemini to scan attached PDFs/Docs in emails to extract agenda items for the calendar event description.

## 📊 DASHBOARD IMPROVEMENTS (Feedback-Driven)
- [ ] **Live Backend Hook**: Transition the simulator from static data to a real-time WebSocket connection that streams live logs from `agent.log`.
- [ ] **Prompt Playground**: Add a UI section to test and iterate on system prompts directly within the dashboard.
- [ ] **Calendar Grid View**: Integrate a visual calendar component (e.g., FullCalendar.js) to show the agent's scheduled events vs. conflicts.
- [ ] **Auth Status Indicator**: Add a visual toggle showing the current connection status of Gmail and Calendar APIs.

## 🛡️ SECURITY & PRODUCTION READINESS
- [ ] **Secret Management**: Migrate from `.env` and `priv/` folders to a dedicated secret manager (e.g., AWS Secrets Manager or Google Secret Manager).
- [ ] **Rate Limiting**: Implement token-bucket rate limiting to prevent exceeding Google API or Gemini quotas.
- [ ] **Human-in-the-loop (HITL)**: Add an optional "Approval Mode" where the agent drafts the calendar event but waits for a dashboard click before finalizing.


---
*Last Updated: June 2026*
