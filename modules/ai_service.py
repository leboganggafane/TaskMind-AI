
import json
import logging
import re

from modules.config import GEMINI_API_KEY, GEMINI_MODEL

logger = logging.getLogger(__name__)


class AIServiceError(Exception):
    """Raised when AI processing is unavailable or returns unusable output."""


def _client():
    if not GEMINI_API_KEY:
        raise AIServiceError(
            "Gemini API key not configured. Add GEMINI_API_KEY to your .env file."
        )

    try:
        from google import genai
        from google.genai import types

        retry_options = types.HttpRetryOptions(
            attempts=4,
            initial_delay=1.0,
            max_delay=8.0,
            exp_base=2.0,
            jitter=0.5,
            http_status_codes=[408, 500, 502, 503, 504, 529]
        )

        http_options = types.HttpOptions(
            retry_options=retry_options
        )

        return genai.Client(
            api_key=GEMINI_API_KEY,
            http_options=http_options
        )

    except Exception as exc:
        logger.exception("Gemini client initialisation failed.")
        raise AIServiceError(
            "Could not initialise Gemini. Check your SDK installation."
        ) from exc


def _generate(prompt):
    try:
        client = _client()

        response = client.models.generate_content(
            model=GEMINI_MODEL,
            contents=prompt
        )

        response_text = getattr(response, "text", None)

        if not response_text:
            raise AIServiceError(
                "The AI service returned an empty response."
            )

        return response_text.strip()

    except AIServiceError:
        raise

    except Exception as exc:
        status_code = getattr(exc, "code", None)

        logger.warning(
            "Gemini request failed. Model=%s, status=%s",
            GEMINI_MODEL,
            status_code
        )

        if status_code == 503:
            message = (
                "Gemini is temporarily unavailable due to high demand. "
                "Please try again later."
            )
        elif status_code == 429:
            message = (
                "Gemini API usage limit reached. "
                "Check your API quota and try again later."
            )
        elif status_code in (401, 403):
            message = (
                "Gemini authentication failed. "
                "Check your API key and project permissions."
            )
        else:
            message = (
                "Gemini could not process your request. "
                "Check your internet connection and API configuration."
            )

        raise AIServiceError(message) from exc


def analyse_note(note_text):
    prompt = f"""
You are TaskMind AI, a careful productivity assistant.

Analyse the user's note. Do not invent facts, owners, dates, or commitments.

Return ONLY valid JSON with this structure:
{{
  "summary": "concise summary",
  "tasks": [
    {{
      "description": "actionable task",
      "owner": null,
      "due_date": null,
      "priority": "Medium"
    }}
  ]
}}

Rules:
- Owner must be a person's name only when explicitly stated.
- Otherwise owner must be null.
- Due date must be YYYY-MM-DD only if the note contains an
  unambiguous date.
- If a relative date cannot be resolved safely, return null.
- Priority must be High, Medium, or Low.
- Use Medium when priority is unclear.
- Ignore statements that are not actionable tasks.
- Do not create tasks for completed actions unless follow-up is requested.

NOTE:
{note_text}
"""

    raw = _generate(prompt)

    try:
        cleaned = re.sub(
            r"^```(?:json)?|```$",
            "",
            raw,
            flags=re.MULTILINE
        ).strip()

        data = json.loads(cleaned)

        if not isinstance(data, dict):
            raise ValueError("Expected a JSON object.")

        if not isinstance(data.get("tasks", []), list):
            raise ValueError("Tasks must be a list.")

        summary = str(data.get("summary", "")).strip()
        tasks = []

        for item in data.get("tasks", []):
            if not isinstance(item, dict):
                continue

            description = str(
                item.get("description", "")
            ).strip()

            if not description:
                continue

            due = item.get("due_date")

            if due:
                try:
                    from datetime import date
                    date.fromisoformat(str(due))
                    due = str(due)
                except (ValueError, TypeError):
                    due = None

            priority = item.get("priority", "Medium")

            if priority not in ("High", "Medium", "Low"):
                priority = "Medium"

            tasks.append({
                "description": description,
                "owner": (
                    str(item["owner"]).strip()
                    if item.get("owner")
                    else None
                ),
                "due_date": due,
                "priority": priority
            })

        return {
            "summary": summary,
            "tasks": tasks
        }

    except (json.JSONDecodeError, ValueError, TypeError) as exc:
        logger.warning("Gemini returned an invalid analysis structure.")

        raise AIServiceError(
            "The AI response could not be interpreted. "
            "Please try again or shorten the note."
        ) from exc


def ask_about_context(question, context):
    prompt = f"""
You are TaskMind AI.

Answer the user's question using ONLY the supplied saved notes
and task data.

If the answer is not present, say that the saved information
does not contain it.

Do not invent dates, owners, task statuses or facts.

SAVED CONTEXT:
{json.dumps(context, ensure_ascii=False, default=str)}

QUESTION:
{question}
"""

    return _generate(prompt)
