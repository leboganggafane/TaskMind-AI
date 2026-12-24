# Software Requirements Specification — TaskMind AI

**Version:** 1.0 | **Status:** Approved baseline | **Date:** 22 December 2026

## 1. Purpose and scope
TaskMind AI converts unstructured personal notes into concise summaries and reviewable action items. The single-user application uses Python, Streamlit, SQLite and the Gemini API.

## 2. User and environment
One individual user. Initial environment: Windows, Python, Streamlit web UI, local SQLite database and internet access for Gemini requests.

## 3. Functional requirements
- **FR-01 Notes:** create, view, edit and delete notes.
- **FR-02 Summaries:** submit a note for concise AI summarisation.
- **FR-03 Extraction:** identify actionable items; include owner/date only when explicitly stated; do not fabricate.
- **FR-04 Review:** show proposed tasks for user approval, editing or rejection before saving.
- **FR-05 Task CRUD:** create, view, edit supported fields, delete and change status.
- **FR-06 Priority:** support High, Medium and Low.
- **FR-07 Deadlines:** store ISO dates, identify overdue tasks and show upcoming tasks.
- **FR-08 Dashboard:** show total, pending, completed and overdue counts plus priority/deadline views.
- **FR-09 Assistant:** answer questions using saved notes/tasks; say when context lacks an answer.
- **FR-10 Persistence:** store notes/tasks in SQLite across restarts.
- **FR-11 Validation:** validate required text and dates; handle AI failures without deleting existing records.

## 4. Non-functional requirements
- **NFR-01 Usability:** clear navigation and understandable labels.
- **NFR-02 Performance:** local operations should respond promptly; AI latency depends on network/provider.
- **NFR-03 Reliability:** preserve saved data during normal operation.
- **NFR-04 Security:** secrets in environment variables; `.env` excluded from Git; parameterised SQL.
- **NFR-05 Maintainability:** separate UI, database, AI and utility modules.
- **NFR-06 Portability:** setup documented for another compatible computer.
- **NFR-07 Availability:** local note/task management works without AI connectivity.
- **NFR-08 Transparency:** AI output is a suggestion requiring user review.

## 5. Data entities
Notes: id, title, content, summary, created_at, updated_at.
Tasks: id, note_id, description, owner, due_date, priority, status, created_at.

## 6. Acceptance criteria
A user can save a note; generate a summary; extract tasks; review/edit/approve/reject suggestions; manage tasks and status; see accurate dashboard totals; retain data after restart; use contextual Q&A; and run at least three supplied sample cases. Missing owners/dates must not be fabricated.

## 7. Constraints and assumptions
Single-user; local SQLite; Gemini requires network and valid credentials; external API usage is subject to provider availability and terms.
