# Maintenance Plan

- Back up `database/taskmind.db` periodically.
- Keep dependencies updated deliberately and rerun tests after upgrades.
- Rotate the Gemini API key if it is exposed.
- Review AI extraction errors and improve prompts/tests.
- Do not commit database contents or `.env`.
- Add schema migrations before making breaking database changes.
