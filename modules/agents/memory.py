
import re

from modules.database import (
    list_notes,
    list_tasks,
    get_task_notes,
)


STOP_WORDS = {
    "the", "a", "an", "and", "or", "but",
    "is", "are", "was", "were", "to", "of",
    "in", "on", "at", "for", "with", "by",
    "from", "it", "this", "that", "i", "we",
    "you", "my", "our", "your", "me", "us",
    "what", "when", "where", "who", "how",
    "about", "tell", "show", "find", "please",
    "can", "could", "would", "should", "do",
    "does", "did", "have", "has", "had",
    "there", "their", "them", "they",
    "list", "give", "get", "all", "any",
    "which", "task", "tasks", "note", "notes",
    "information", "related", "relevant",
    "been", "being", "were", "was",
}

INTENT_TERMS = {
    "owner": {
        "owner", "assigned", "responsible",
        "person", "people", "who",
    },
    "deadline": {
        "deadline", "deadlines", "due", "date",
        "dates", "when", "upcoming", "overdue",
        "today", "tomorrow", "week", "month",
    },
    "status": {
        "status", "pending", "completed",
        "complete", "finished", "outstanding",
        "unfinished", "incomplete", "done",
    },
    "priority": {
        "priority", "priorities", "urgent",
        "important", "high", "medium", "low",
    },
    "workload": {
        "workload", "overview", "summarise",
        "summarize", "summary", "overall",
        "progress", "everything",
    },
    "focus": {
        "focus", "today", "concentrate",
        "attention", "important", "urgent",
    },
    "note_search": {
        "notes", "note", "discuss", "mention",
        "mentioned", "contains", "contained",
        "document", "documents",
    },
}

BROAD_TASK_TERMS = {
    "workload",
    "overview",
    "summarise",
    "summarize",
    "summary",
    "progress",
    "focus",
    "today",
    "tomorrow",
    "everything",
    "overall",
}

BROAD_NOTE_TERMS = {
    "workload",
    "overview",
    "summarise",
    "summarize",
    "summary",
    "progress",
}


def normalise_word(word):
    """Apply simple suffix normalisation for keyword matching."""

    word = word.lower()

    if len(word) > 5 and word.endswith("ies"):
        return word[:-3] + "y"

    if len(word) > 4 and word.endswith("s") and not word.endswith("ss"):
        return word[:-1]

    return word


def extract_keywords(text):
    """Extract meaningful normalised search keywords."""

    words = re.findall(r"\b[\w']+\b", str(text).lower())

    return {
        normalise_word(word)
        for word in words
        if word not in STOP_WORDS and len(word) > 1
    }


class AgentMemory:
    """
    Retrieves and ranks relevant TaskMind records.

    Uses local SQLite data only. It does not modify
    records or invent information.
    """

    def detect_intents(self, question):
        """Identify the information categories requested."""

        words = extract_keywords(question)
        detected = set()

        for intent, terms in INTENT_TERMS.items():
            normalised_terms = {
                normalise_word(term) for term in terms
            }

            if words.intersection(normalised_terms):
                detected.add(intent)

        return detected

    def _score_record(self, question_keywords, record, fields):
        """Calculate a relevance score for a database record."""

        score = 0

        for field, weight in fields:
            value = str(record.get(field) or "")
            field_keywords = extract_keywords(value)

            matches = question_keywords.intersection(
                field_keywords
            )

            score += len(matches) * weight

        return score

    def _is_broad_task_question(self, question, intents):
        """Determine whether a question needs wider task context."""

        words = extract_keywords(question)

        return (
            bool(words.intersection(BROAD_TASK_TERMS))
            or "workload" in intents
            or "focus" in intents
        )

    def _is_broad_note_question(self, question, intents):
        """Determine whether a question needs wider note context."""

        words = extract_keywords(question)

        return (
            bool(words.intersection(BROAD_NOTE_TERMS))
            or "workload" in intents
        )

    def retrieve_records(self, question, limit=5):
        """
        Return structured evidence from saved notes and tasks.

        Supports:
        - Specific keyword searches.
        - Owner, deadline, status and priority searches.
        - Broader workload and focus questions.
        - Note and task relationship retrieval.

        Records retain their actual database IDs.
        """

        if not isinstance(question, str):
            raise TypeError("Question must be a string.")

        if (
            not isinstance(limit, int)
            or isinstance(limit, bool)
            or limit < 1
        ):
            raise ValueError("Limit must be a positive integer.")

        keywords = extract_keywords(question)

        intents = self.detect_intents(question)

        broad_task_query = self._is_broad_task_question(
            question,
            intents
        )

        broad_note_query = self._is_broad_note_question(
            question,
            intents
        )

        if not keywords and not broad_task_query and not broad_note_query:
            return {
                "notes": [],
                "tasks": [],
                "intents": sorted(intents),
            }

        notes = list_notes()
        tasks = list_tasks()

        scored_notes = []

        for note in notes:
            score = self._score_record(
                keywords,
                note,
                [
                    ("title", 4),
                    ("summary", 2),
                    ("content", 1),
                ],
            )

            if broad_note_query:
                score += 2

            if score > 0:
                scored_notes.append({
                    "score": score,
                    "record": note,
                })

        scored_notes.sort(
            key=lambda item: (
                -item["score"],
                item["record"]["id"],
            )
        )

        scored_tasks = []

        for task in tasks:
            score = self._score_record(
                keywords,
                task,
                [
                    ("description", 3),
                    ("owner", 4),
                    ("due_date", 3),
                    ("priority", 2),
                    ("status", 2),
                ],
            )

            if "owner" in intents and task.get("owner"):
                score += 1

            if "deadline" in intents and task.get("due_date"):
                score += 1

            if "status" in intents:
                score += 1

            if "priority" in intents:
                score += 1

            # Broad questions need enough task context
            # to produce a useful workload overview.
            if broad_task_query:
                score += 2

            if score > 0:
                try:
                    related_notes = get_task_notes(task["id"])
                except Exception:
                    related_notes = []

                scored_tasks.append({
                    "score": score,
                    "record": task,
                    "related_notes": related_notes,
                })

        scored_tasks.sort(
            key=lambda item: (
                -item["score"],
                item["record"]["id"],
            )
        )

        return {
            "notes": [
                item["record"]
                for item in scored_notes[:limit]
            ],
            "tasks": [
                {
                    **item["record"],
                    "related_notes": item["related_notes"],
                    "relevance_score": item["score"],
                }
                for item in scored_tasks[:limit]
            ],
            "intents": sorted(intents),
        }

    def retrieve_context(self, question, limit=5):
        """
        Maintain compatibility with existing components.

        Returns readable evidence for the native assistant
        and optional Gemini provider.
        """

        evidence = self.retrieve_records(question, limit)

        context = []

        context.append("RELEVANT SAVED NOTES:")

        for note in evidence["notes"]:
            context.append(
                f"\nNote ID: {note['id']}\n"
                f"Title: {note.get('title') or 'Untitled'}\n"
                f"Content: {note.get('content') or ''}\n"
                f"Summary: {note.get('summary') or 'Not available'}"
            )

        context.append("\nRELEVANT SAVED TASKS:")

        for task in evidence["tasks"]:
            context.append(
                f"\nTask ID: {task['id']}\n"
                f"Description: {task.get('description') or ''}\n"
                f"Owner: {task.get('owner') or 'Not assigned'}\n"
                f"Due date: {task.get('due_date') or 'Not specified'}\n"
                f"Priority: {task.get('priority') or 'Not specified'}\n"
                f"Status: {task.get('status') or 'Not specified'}"
            )

            related_notes = task.get("related_notes", [])

            if related_notes:
                source_titles = [
                    f"{note.get('title')} (ID: {note['id']})"
                    for note in related_notes
                ]

                context.append(
                    "Related notes: " + ", ".join(source_titles)
                )

        if not evidence["notes"] and not evidence["tasks"]:
            context.append(
                "No relevant saved notes or tasks were found."
            )

        return "\n".join(context)


# Shared memory instance.
memory = AgentMemory()
