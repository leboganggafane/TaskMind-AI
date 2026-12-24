# System Design Specification — TaskMind AI

## Architecture
A lightweight three-layer design:
1. Presentation: Streamlit pages and forms.
2. Application/services: note/task workflows and Gemini service.
3. Data: SQLite persistence through parameterised SQL.

## Components
- `app.py`: navigation, forms, dashboard and interaction flow.
- `modules/database.py`: schema, CRUD and statistics.
- `modules/ai_service.py`: Gemini requests, JSON parsing and error handling.
- `modules/config.py`: environment configuration.
- `modules/utils.py`: shared validation helpers.

## Key design decisions
- SQLite is local and does not require a separate database server.
- AI extraction returns suggestions, not direct database writes.
- User review is the approval boundary.
- AI service errors are isolated from database operations.
- Dates use ISO `YYYY-MM-DD` strings.
- API credentials are externalised in `.env`.

## AI failure mitigation
The AI may hallucinate a deadline or owner. The prompt explicitly prohibits invention, the parser rejects malformed dates, and the interface requires a human to review all proposed tasks before saving. Human review reduces risk but does not guarantee perfect extraction.

## Known limitations
The initial date extraction relies on the model and strict ISO-date validation. Ambiguous relative dates are left blank. This first version does not provide authentication, remote sync, automatic backups or calendar integration.
