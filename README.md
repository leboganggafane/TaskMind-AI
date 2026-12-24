# TaskMind AI

TaskMind AI is a personal productivity application that transforms unstructured notes into organised summaries and actionable tasks.

It combines a local Python intelligence engine with optional Google Gemini integration, allowing the application to continue working when cloud AI is unavailable.

## Features

### Smart Notes
- Create, view, edit and delete notes.
- Generate summaries from saved notes.
- Extract actionable tasks from unstructured text.
- Review and approve suggested tasks before saving them.
- Link tasks to the notes from which they originated.

### Task Management
- Create, edit and delete tasks.
- Assign task owners.
- Set due dates and priority levels.
- Track pending and completed tasks.
- Filter tasks by status and priority.

### Dashboard
- View task statistics.
- Monitor upcoming and overdue deadlines.
- View task priorities and completion status.
- Identify high-priority tasks.

### Assistant
- Ask questions about saved notes and tasks.
- Search tasks by owner, priority, status and deadlines.
- Ask follow-up questions using conversation context.
- Start independent conversations.

### Data and Privacy
- Local SQLite database storage.
- Native offline intelligence.
- Optional Gemini cloud processing.
- Human review before extracted tasks are saved.

## Technology Stack

| Component | Technology |
|---|---|
| Programming language | Python |
| User interface | Streamlit |
| Database | SQLite |
| Local intelligence | Custom Python processing engine |
| Optional cloud AI | Google Gemini |
| AI integration | Google Gen AI SDK |
| Configuration | python-dotenv |
| Automated testing | pytest |

## Requirements

- Python 3.10 or later.
- pip.
- Internet connection and a Gemini API key only when using cloud AI.

Gemini is optional. Core note and task management features and native intelligence are designed to work locally.

## Installation and Setup

### 1. Clone the repository

```cmd
git clone https://github.com/leboganggafane/TaskMind-AI.git
cd TaskMind-AI
```

The repository is publicly available on GitHub at https://github.com/leboganggafane/TaskMind-AI.

### 2. Create a virtual environment

```cmd
python -m venv .venv
```

### 3. Activate the environment

```cmd
.venv\Scripts\activate
```

### 4. Install dependencies

```cmd
python -m pip install -r requirements.txt
```

### 5. Configure environment variables

```cmd
if not exist .env copy .env.example .env
```

To enable Gemini, open `.env` and add your API key:

```text
GEMINI_API_KEY=your_api_key_here
```

Keep your API key private. Never commit `.env` to GitHub.

Gemini configuration is optional.

### 6. Start the application

```cmd
streamlit run app.py
```

Open the local address displayed in the terminal, normally:

```text
http://localhost:8501
```

## Running Automated Tests

From the project root, run:

```cmd
python -m pytest -v
```

The automated test suite uses isolated test databases and does not require a Gemini API key.

### Latest Test Results

On 24 December 2026:

- Total automated tests: 84
- Passed: 84
- Failed: 0

## Sample Test Notes

Three sample note sets are included in the `samples/` directory:

| File | Testing purpose |
|---|---|
| 01_meeting_notes.txt | Meeting actions, owners and relative dates |
| 02_personal_notes.txt | Personal reminders and deadlines |
| 03_project_notes.txt | Project priorities, responsibilities and deadlines |

The three sample note sets were manually tested in the application.

Testing included:
- Generating summaries from unstructured notes.
- Extracting actionable tasks.
- Identifying task owners where specified.
- Recognising explicit deadlines.
- Reviewing suggested tasks before saving.
- Linking tasks to their source notes.

Task extraction and ownership were verified. Priority interpretation and date handling should still be reviewed by users where the source wording is ambiguous.

## System Architecture

TaskMind AI uses a modular architecture:

```text
Streamlit User Interface
          |
          v
Application Controller
          |
          v
Intelligence Layer
     /          \
    v            v
Native Engine   Gemini Provider
    |            |
    v            v
    Local Processing
          |
          v
     SQLite Database
```

The native Python engine provides local text processing, summarisation, task extraction and task assistance.

The optional Gemini provider extends the application's cloud AI capabilities. When cloud processing is unavailable, the application can fall back to its native engine.

## AI Usage and Human Oversight

TaskMind AI uses two intelligence approaches:

- **Native intelligence:** Custom Python logic for local processing and task assistance.
- **Gemini integration:** Optional cloud-based processing for supported AI operations.

AI-generated task suggestions are not automatically saved. Users can review and approve suggestions before adding them to their task list.

The system attempts to identify task descriptions, owners, deadlines and priorities from supplied text. Extracted information should still be checked by the user.

## Example AI Error and Mitigation

During testing, the Gemini API returned a `429` response because its request quota was exceeded.

**Impact:** Cloud AI processing was temporarily unavailable.

**Mitigation:** TaskMind used its native local intelligence engine as a fallback, allowing the application to continue providing supported functionality without depending entirely on the cloud provider.

This demonstrates the importance of provider fallback and local processing.

## Design Decisions

- **Python:** Provides the main application logic and intelligence processing.
- **Streamlit:** Enables rapid development of an interactive web interface.
- **SQLite:** Provides persistent local storage without requiring a separate database server.
- **Modular architecture:** Separates the interface, intelligence, database and provider responsibilities.
- **Hybrid intelligence:** Reduces dependence on a single external AI provider.
- **Human approval:** Prevents unreviewed task suggestions from being automatically added.

## Security and Privacy

- API keys are stored in environment variables.
- `.env` is excluded from version control.
- Database operations use parameterised SQL.
- Notes and tasks are stored in the local SQLite database.
- When Gemini cloud processing is used, relevant content may be transmitted to Google's services.
- Users should avoid submitting sensitive personal information to cloud AI services.

## Known Limitations

- Designed for a single user.
- No user authentication or multi-user access.
- No cloud synchronisation.
- AI extraction and summarisation may require manual correction.
- Gemini availability depends on external API access and quota limits.
- No calendar integration or push notifications.
- No automatic cloud backup.

## Future Improvements

- Machine-learning-based task extraction.
- More advanced natural-language date interpretation.
- Calendar integration and reminders.
- Optional local language models.
- Automated database backups.
- Multi-user support and authentication.
- Improved task recommendations and productivity analytics.

## Repository Checklist

- [x] Project structure established.
- [x] Three sample note sets included.
- [x] Automated test suite implemented.
- [x] 84 automated tests passing.
- [x] Three sample note sets manually tested.
- [x] Complete final documentation review.
- [x] Inspect repository for secrets and unnecessary files.
- [x] Publish the project to a public GitHub repository.

## Reference

Google Gen AI Python SDK documentation:

https://googleapis.github.io/python-genai/