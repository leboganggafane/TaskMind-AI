# Feasibility Study — TaskMind AI

**Version:** 1.0 | **Status:** Approved baseline | **Date:** 22 December 2026

## Technical feasibility
Python, Streamlit and SQLite provide a practical local application stack. The Google Gen AI Python SDK supports Gemini integration. AI features depend on API access, quota and connectivity.

## Economic feasibility
Core tools are available without an initial software licence fee. API usage or hosting may introduce costs; monitor provider pricing and free-tier limits.

## Operational feasibility
A single-user dashboard with notes, tasks and an AI assistant is operationally straightforward. Human review is required before AI suggestions become saved tasks.

## Security and privacy
Keep API credentials in `.env`, exclude that file from version control, use parameterised SQL, minimise external data transfer and disclose that selected note content is sent to an external AI provider.

## Risks and mitigations
- API unavailable: retain local note/task features and show a clear error.
- Incorrect AI extraction: require user review and editing.
- API key exposure: use environment variables and `.gitignore`.
- Scope expansion: prioritise core requirements.
- Data loss: keep the database local and advise backups.

## Conclusion
The project is feasible as a small, incremental single-user application.
