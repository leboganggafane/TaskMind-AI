
import re


HIGH_PRIORITY_KEYWORDS = [
    "urgent",
    "urgently",
    "asap",
    "immediately",
    "critical",
    "emergency",
    "deadline today",
    "overdue",
    "high priority",
    "must be completed today",
    "due today",
]

MEDIUM_PRIORITY_KEYWORDS = [
    "medium priority",
    "normal priority",
]

LOW_PRIORITY_KEYWORDS = [
    "when possible",
    "someday",
    "eventually",
    "if time allows",
    "not urgent",
    "low priority",
    "optional",
    "when convenient",
]


def _contains_keyword(text, keyword):
    """Check whether a keyword or phrase appears in the text."""
    pattern = r"(?<!\w)" + re.escape(keyword) + r"(?!\w)"
    return re.search(pattern, text) is not None


def detect_priority(text):
    """
    Detect task priority from explicit wording.

    Priority order:
    1. Low-priority and negative urgency instructions.
    2. Explicit medium-priority instructions.
    3. High-priority and urgency instructions.
    4. Medium as the default.
    """
    if not isinstance(text, str):
        raise TypeError("Priority input must be a string.")

    normalised_text = " ".join(text.lower().split())

    # Check low priority first so "not urgent" is not classified as High.
    for keyword in LOW_PRIORITY_KEYWORDS:
        if _contains_keyword(normalised_text, keyword):
            return "Low"

    for keyword in MEDIUM_PRIORITY_KEYWORDS:
        if _contains_keyword(normalised_text, keyword):
            return "Medium"

    for keyword in HIGH_PRIORITY_KEYWORDS:
        if _contains_keyword(normalised_text, keyword):
            return "High"

    return "Medium"


def apply_priorities(tasks):
    """
    Apply detected priorities to extracted tasks.

    Considers the task description, original sentence,
    and any separate priority context.
    """
    if not isinstance(tasks, list):
        raise TypeError("Tasks must be provided as a list.")

    prioritised_tasks = []

    for task in tasks:
        if not isinstance(task, dict):
            raise TypeError("Each task must be a dictionary.")

        updated_task = task.copy()

        priority_text = " ".join(
            str(updated_task.get(field) or "")
            for field in (
                "description",
                "source_sentence",
                "priority_context",
            )
        )

        updated_task["priority"] = detect_priority(priority_text)

        prioritised_tasks.append(updated_task)

    return prioritised_tasks
