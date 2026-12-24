
import re
from datetime import date, timedelta

from modules.agents.memory import extract_keywords


class TaskQueryEngine:
    """
    Converts natural-language task questions into structured
    filters and applies all requested conditions together.

    This component operates entirely on local task records.
    """

    STATUS_TERMS = {
        "pending": {
            "pending", "outstanding", "unfinished",
            "incomplete", "not completed"
        },
        "completed": {
            "completed", "finished", "done"
        },
    }

    PRIORITY_TERMS = {
        "high": {"high priority", "high-priority"},
        "medium": {"medium priority", "medium-priority"},
        "low": {"low priority", "low-priority"},
    }

    INTENT_WORDS = {
        "show", "list", "find", "give", "get",
        "which", "what", "who", "are", "is",
        "the", "all", "my", "me", "tasks",
        "task", "assigned", "assignment",
        "owner", "responsible", "person",
        "people", "priority", "urgent",
        "important", "high", "medium", "low",
        "status", "pending", "outstanding",
        "unfinished", "incomplete", "completed",
        "finished", "done", "deadline", "deadlines",
        "due", "date", "dates", "upcoming",
        "overdue", "today", "tomorrow",
        "week", "month", "this", "next",
        "for", "to", "by", "with", "and",
        "please", "have", "has", "been",

        # General task context, not specific task topics.
        "project", "projects", "work", "working",
        "tasklist", "taskslist",
    }

    def _find_owner(self, question, tasks):
        """Identify an owner from actual task records."""

        text = question.lower()

        owners = {
            task.get("owner").strip()
            for task in tasks
            if task.get("owner")
        }

        matches = []

        for owner in owners:
            pattern = (
                r"(?<!\w)"
                + re.escape(owner.lower())
                + r"(?:['’]s)?"
                + r"(?!\w)"
            )

            if re.search(pattern, text):
                matches.append(owner)

        if not matches:
            return None

        return max(matches, key=len)

    def _find_status(self, question):
        """Identify an explicitly requested task status."""

        text = question.lower()

        for status, terms in self.STATUS_TERMS.items():
            for term in terms:
                if re.search(
                    r"\b" + re.escape(term) + r"\b",
                    text
                ):
                    return status

        return None

    def _find_priority(self, question):
        """Identify an explicitly requested priority."""

        text = question.lower()

        for priority, terms in self.PRIORITY_TERMS.items():
            for term in terms:
                if term in text:
                    return priority

        if re.search(r"\burgent\b", text):
            return "high"

        return None

    def _find_date_range(self, question, today):
        """Interpret common deadline expressions."""

        text = question.lower()

        if re.search(r"\boverdue\b", text):
            return {
                "type": "overdue",
                "start": None,
                "end": today - timedelta(days=1),
            }

        if re.search(r"\bdue today\b|\btoday\b", text):
            return {
                "type": "today",
                "start": today,
                "end": today,
            }

        if re.search(r"\btomorrow\b", text):
            tomorrow = today + timedelta(days=1)

            return {
                "type": "tomorrow",
                "start": tomorrow,
                "end": tomorrow,
            }

        if re.search(
            r"\bnext 7 days\b|\bnext seven days\b|"
            r"\bdue this week\b|\bupcoming\b",
            text
        ):
            return {
                "type": "upcoming",
                "start": today,
                "end": today + timedelta(days=7),
            }

        if re.search(r"\bnext week\b", text):
            days_until_monday = 7 - today.weekday()

            start = today + timedelta(days=days_until_monday)
            end = start + timedelta(days=6)

            return {
                "type": "next_week",
                "start": start,
                "end": end,
            }

        if re.search(r"\bthis week\b", text):
            start = today - timedelta(days=today.weekday())
            end = start + timedelta(days=6)

            return {
                "type": "this_week",
                "start": start,
                "end": end,
            }

        if re.search(r"\bnext month\b", text):
            if today.month == 12:
                start = date(today.year + 1, 1, 1)
            else:
                start = date(today.year, today.month + 1, 1)

            if start.month == 12:
                end = (
                    date(start.year + 1, 1, 1)
                    - timedelta(days=1)
                )
            else:
                end = (
                    date(start.year, start.month + 1, 1)
                    - timedelta(days=1)
                )

            return {
                "type": "next_month",
                "start": start,
                "end": end,
            }

        if re.search(r"\bthis month\b", text):
            if today.month == 12:
                end = (
                    date(today.year + 1, 1, 1)
                    - timedelta(days=1)
                )
            else:
                end = (
                    date(today.year, today.month + 1, 1)
                    - timedelta(days=1)
                )

            return {
                "type": "this_month",
                "start": date(today.year, today.month, 1),
                "end": end,
            }

        return None

    def parse_question(self, question, tasks=None, today=None):
        """Extract structured conditions from a question."""

        if not isinstance(question, str):
            raise TypeError("Question must be a string.")

        if tasks is None:
            tasks = []

        if today is None:
            today = date.today()

        return {
            "owner": self._find_owner(question, tasks),
            "status": self._find_status(question),
            "priority": self._find_priority(question),
            "date_range": self._find_date_range(question, today),
            "topic": self._find_topic(question, tasks),
        }

    def _find_topic(self, question, tasks):
        """Extract specific task topics after removing filter terms."""

        keywords = extract_keywords(question)

        ignored = {
            word.lower()
            for word in self.INTENT_WORDS
        }

        for task in tasks:
            owner = task.get("owner")

            if owner:
                ignored.update(extract_keywords(owner))

        topic = keywords - ignored

        return sorted(topic)

    def filter_tasks(self, tasks, filters, today=None):
        """Apply all recognised filters together."""

        if today is None:
            today = date.today()

        results = []

        for task in tasks:

            if filters.get("owner"):
                if (
                    (task.get("owner") or "").lower()
                    != filters["owner"].lower()
                ):
                    continue

            if filters.get("status"):
                if (
                    (task.get("status") or "").lower()
                    != filters["status"].lower()
                ):
                    continue

            if filters.get("priority"):
                if (
                    (task.get("priority") or "").lower()
                    != filters["priority"].lower()
                ):
                    continue

            date_range = filters.get("date_range")

            if date_range:
                due_value = task.get("due_date")

                if not due_value:
                    continue

                try:
                    due_date = date.fromisoformat(
                        str(due_value)[:10]
                    )
                except (ValueError, TypeError):
                    continue

                if date_range["type"] == "overdue":
                    if due_date >= today:
                        continue

                    if (
                        not filters.get("status")
                        and (task.get("status") or "").lower()
                        == "completed"
                    ):
                        continue

                else:
                    if not (
                        date_range["start"]
                        <= due_date
                        <= date_range["end"]
                    ):
                        continue

            topic = filters.get("topic", [])

            if topic:
                description_words = extract_keywords(
                    task.get("description", "")
                )

                if not set(topic).intersection(description_words):
                    continue

            results.append(task)

        results.sort(
            key=lambda task: (
                task.get("due_date") or "9999-12-31",
                task.get("id", 0),
            )
        )

        return results


# Shared query engine instance.
query_engine = TaskQueryEngine()
