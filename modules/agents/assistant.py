
import re
from datetime import date, timedelta

from modules.agents.memory import memory
from modules.agents.query_engine import query_engine


class OfflineAssistant:
    """
    Evidence-based offline productivity assistant.

    Uses local TaskMind memory and a structured query engine
    to answer questions about saved notes and tasks.
    """

    def __init__(self):
        self.memory = memory
        self.query_engine = query_engine

    def _detect_question_type(self, question):
        text = question.lower()

        if re.search(
            r"\b(workload|summarise|summarize|overview|overall progress|current workload)\b",
            text
        ):
            return "workload"

        if re.search(
            r"\b(focus|concentrate|what should i do|what should i focus on)\b",
            text
        ):
            return "focus"

        if re.search(
            r"\b(notes?|discuss|discussed|mention|mentioned|documents?)\b",
            text
        ):
            return "note_search"

        if re.search(
            r"\b(who|owner|assigned|responsible)\b",
            text
        ):
            return "owner"

        if re.search(
            r"\b(when|deadlines?|due dates?|upcoming|overdue|today|tomorrow|next week|this week|this month|next month)\b",
            text
        ):
            return "deadline"

        if re.search(
            r"\b(status|pending|completed|finished|outstanding|unfinished|incomplete)\b",
            text
        ):
            return "status"

        if re.search(
            r"\b(priorities?|urgent|important|high priority|medium priority|low priority)\b",
            text
        ):
            return "priority"

        if re.search(
            r"\b(list|all tasks|show tasks|what tasks|which tasks|tasks)\b",
            text
        ):
            return "tasks"

        return "general"

    def _get_due_date(self, task):
        value = task.get("due_date")

        if not value:
            return None

        try:
            return date.fromisoformat(str(value)[:10])
        except (ValueError, TypeError):
            return None

    def _format_sources(self, notes, tasks):
        sources = []
        seen = set()

        def add_source(reference):
            if reference not in seen:
                sources.append(reference)
                seen.add(reference)

        for task in tasks:
            add_source(
                f"Task: {task.get('description', 'Untitled')} "
                f"(ID: {task['id']})"
            )

            for note in task.get("related_notes", []):
                add_source(
                    f"Note: {note.get('title', 'Untitled')} "
                    f"(ID: {note['id']})"
                )

        for note in notes:
            add_source(
                f"Note: {note.get('title', 'Untitled')} "
                f"(ID: {note['id']})"
            )

        return sources

    def _build_workload_answer(self, tasks):
        if not tasks:
            return "There are no saved tasks to summarise."

        pending = [
            task for task in tasks
            if str(task.get("status", "")).lower() == "pending"
        ]

        completed = [
            task for task in tasks
            if str(task.get("status", "")).lower() == "completed"
        ]

        high_priority = [
            task for task in pending
            if str(task.get("priority", "")).lower() == "high"
        ]

        today = date.today()

        overdue = [
            task for task in pending
            if (
                self._get_due_date(task) is not None
                and self._get_due_date(task) < today
            )
        ]

        upcoming = [
            task for task in pending
            if (
                self._get_due_date(task) is not None
                and today <= self._get_due_date(task)
                <= today + timedelta(days=7)
            )
        ]

        lines = [
            "Here is your current workload overview:",
            f"- Total tasks: {len(tasks)}",
            f"- Pending tasks: {len(pending)}",
            f"- Completed tasks: {len(completed)}",
            f"- High-priority pending tasks: {len(high_priority)}",
            f"- Overdue tasks: {len(overdue)}",
            f"- Tasks due within seven days: {len(upcoming)}",
        ]

        if high_priority:
            lines.append("\nHigh-priority work:")

            for task in high_priority:
                lines.append(
                    f"- {task['description']} "
                    f"(Owner: {task.get('owner') or 'Not assigned'})."
                )

        if upcoming:
            lines.append("\nUpcoming deadlines:")

            for task in upcoming:
                lines.append(
                    f"- {task['description']}: {task['due_date']}."
                )

        return "\n".join(lines)

    def _select_focus_tasks(self, tasks, urgent_only=False):
        pending = [
            task for task in tasks
            if str(task.get("status", "")).lower() == "pending"
        ]

        if urgent_only:
            return [
                task for task in pending
                if str(task.get("priority", "")).lower() == "high"
            ]

        today = date.today()
        next_week = today + timedelta(days=7)

        selected = []
        seen = set()

        def add(items):
            for task in items:
                task_id = task.get("id")

                if task_id not in seen:
                    selected.append(task)
                    seen.add(task_id)

        overdue = []
        due_today = []
        high_priority = []
        upcoming = []

        for task in pending:
            due_date = self._get_due_date(task)

            if due_date:
                if due_date < today:
                    overdue.append(task)
                elif due_date == today:
                    due_today.append(task)
                elif due_date <= next_week:
                    upcoming.append(task)

            if str(task.get("priority", "")).lower() == "high":
                high_priority.append(task)

        add(overdue)
        add(due_today)
        add(high_priority)
        add(upcoming)

        if not selected:
            add(pending)

        return selected

    def _build_focus_answer(self, tasks, urgent_only=False):
        selected = self._select_focus_tasks(
            tasks,
            urgent_only=urgent_only
        )

        if not selected:
            if urgent_only:
                return (
                    "There are currently no unfinished "
                    "high-priority tasks."
                )

            return "You currently have no pending tasks to focus on."

        heading = (
            "Here are your unfinished urgent tasks:"
            if urgent_only
            else "Here are the tasks worth focusing on:"
        )

        lines = [heading]

        for task in selected:
            due_date = self._get_due_date(task)
            reasons = []

            if due_date:
                if due_date < date.today():
                    reasons.append("Overdue")
                elif due_date == date.today():
                    reasons.append("Due today")
                elif due_date <= date.today() + timedelta(days=7):
                    reasons.append("Due within seven days")

            if str(task.get("priority", "")).lower() == "high":
                reasons.append("High priority")

            lines.append(
                f"- {task['description']} "
                f"(Owner: {task.get('owner') or 'Not assigned'}, "
                f"Priority: {task.get('priority') or 'Not specified'}, "
                f"Due: {task.get('due_date') or 'Not specified'}, "
                f"Reason: {', '.join(reasons) or 'Pending'})."
            )

        lines.append(
            "\nThis list is based on saved priorities, statuses "
            "and deadlines."
        )

        return "\n".join(lines)

    def _build_note_answer(self, notes):
        if not notes:
            return "I couldn't find any saved notes matching that topic."

        lines = ["Here are the matching saved notes:"]

        for note in notes:
            summary = (
                note.get("summary")
                or note.get("content")
                or "No content available."
            )

            lines.append(
                f"- {note.get('title', 'Untitled')} "
                f"(Note ID: {note['id']}): {summary}"
            )

        return "\n".join(lines)

    def _build_task_answer(self, tasks, question_type):
        if not tasks:
            return self._empty_result_message(question_type)

        if question_type == "owner":
            assigned = [
                task for task in tasks
                if task.get("owner")
            ]

            if not assigned:
                return "No owners are recorded for the matching tasks."

            lines = ["Here are the matching task assignments:"]

            for task in assigned:
                lines.append(
                    f"- {task['owner']} is responsible for "
                    f"{task['description']}."
                )

            return "\n".join(lines)

        if question_type == "deadline":
            lines = ["Here are the matching task deadlines:"]

            for task in tasks:
                lines.append(
                    f"- {task['description']}: "
                    f"{task.get('due_date') or 'No deadline recorded'} "
                    f"(Status: {task.get('status')})."
                )

            return "\n".join(lines)

        if question_type == "priority":
            lines = ["Here are the matching task priorities:"]

            for task in tasks:
                lines.append(
                    f"- {task['description']}: "
                    f"{task.get('priority')} priority "
                    f"(Owner: {task.get('owner') or 'Not assigned'}, "
                    f"Status: {task.get('status')})."
                )

            return "\n".join(lines)

        if question_type == "status":
            lines = ["Here are the matching task statuses:"]

            for task in tasks:
                lines.append(
                    f"- {task['description']}: {task.get('status')}."
                )

            return "\n".join(lines)

        lines = ["Here are the matching saved tasks:"]

        for task in tasks:
            lines.append(
                f"- {task['description']} | "
                f"Owner: {task.get('owner') or 'Not assigned'} | "
                f"Due: {task.get('due_date') or 'Not specified'} | "
                f"Priority: {task.get('priority')} | "
                f"Status: {task.get('status')}"
            )

        return "\n".join(lines)

    def _empty_result_message(self, question_type):
        messages = {
            "owner": "I couldn't find tasks matching the requested owner and other conditions.",
            "priority": "No tasks match the requested priority and other conditions.",
            "status": "No tasks match the requested status and other conditions.",
            "deadline": "No tasks match the requested deadline and other conditions.",
            "tasks": "No matching tasks were found.",
        }

        return messages.get(
            question_type,
            "I couldn't find any tasks matching all the requested conditions."
        )

    def _build_general_answer(self, notes, tasks):
        if not notes and not tasks:
            return (
                "I couldn't find sufficiently relevant information "
                "in your saved notes or tasks."
            )

        lines = []

        if tasks:
            lines.append("Relevant saved tasks:")

            for task in tasks:
                lines.append(
                    f"- {task['description']} "
                    f"(Owner: {task.get('owner') or 'Not assigned'}, "
                    f"Due: {task.get('due_date') or 'Not specified'}, "
                    f"Priority: {task.get('priority')}, "
                    f"Status: {task.get('status')})."
                )

        if notes:
            lines.append("\nRelevant saved notes:")

            for note in notes:
                summary = (
                    note.get("summary")
                    or note.get("content")
                    or "No content available."
                )

                lines.append(
                    f"- {note.get('title', 'Untitled')}: {summary}"
                )

        return "\n".join(lines)

    def _build_answer(self, question, question_type, notes, tasks):
        text = question.lower()

        if question_type == "workload":
            return self._build_workload_answer(tasks)

        if question_type == "focus":
            urgent_only = bool(
                re.search(
                    r"\burgent\b|\bunfinished\b|\bincomplete\b",
                    text
                )
            )

            return self._build_focus_answer(
                tasks,
                urgent_only=urgent_only
            )

        if question_type == "note_search":
            return self._build_note_answer(notes)

        if question_type in {
            "owner", "deadline", "priority", "status", "tasks"
        }:
            return self._build_task_answer(
                tasks,
                question_type
            )

        return self._build_general_answer(notes, tasks)

    def answer_question(self, question):
        """Answer a question using local TaskMind memory."""

        if not isinstance(question, str):
            raise TypeError("Question must be a string.")

        if not question.strip():
            return {
                "answer": "Please enter a question.",
                "sources": [],
                "provider": "native",
                "fallback_used": False,
            }

        evidence = self.memory.retrieve_records(
            question,
            limit=20
        )

        notes = evidence.get("notes", [])
        retrieved_tasks = evidence.get("tasks", [])

        question_type = self._detect_question_type(question)

        # Workload and focus queries need the complete task collection.
        if question_type in {"workload", "focus"}:
            tasks = retrieved_tasks

            # Retrieve all stored tasks when the memory result is limited.
            from modules.database import list_tasks
            tasks = list_tasks()

        else:
            # Parse and apply all requested conditions together.
            filters = self.query_engine.parse_question(
                question,
                retrieved_tasks
            )

            tasks = self.query_engine.filter_tasks(
                retrieved_tasks,
                filters
            )

            # Owner-only questions may retrieve tasks whose owner
            # matches even when the task description is not relevant.
            if filters.get("owner") and not tasks:
                from modules.database import list_tasks

                all_tasks = list_tasks()

                filters = self.query_engine.parse_question(
                    question,
                    all_tasks
                )

                tasks = self.query_engine.filter_tasks(
                    all_tasks,
                    filters
                )

        if question_type == "note_search":
            tasks = []

        answer = self._build_answer(
            question,
            question_type,
            notes,
            tasks
        )

        relevant_notes = (
            notes if question_type == "note_search" else []
        )

        sources = self._format_sources(
            relevant_notes,
            tasks
        )

        return {
            "answer": answer,
            "sources": sources,
            "provider": "native",
            "fallback_used": False,
        }


offline_assistant = OfflineAssistant()
