
from modules.intelligence.text_processor import (
    clean_text,
    word_count
)

from modules.intelligence.summarizer import summarize

from modules.intelligence.task_extractor import extract_tasks

from modules.intelligence.prioritizer import apply_priorities


class TaskMindEngine:
    """
    Central offline intelligence engine.

    Coordinates text processing, summarisation,
    task extraction and priority detection.
    """

    def __init__(self):
        self.engine_name = "TaskMind Native Intelligence Engine"
        self.version = "1.0.0"

    def analyse_note(self, note_text):
        """
        Analyse a note and return its summary and tasks.
        """

        if not isinstance(note_text, str):
            raise TypeError("Note must be a string.")

        cleaned_text = clean_text(note_text)

        if not cleaned_text:
            return {
                "summary": "",
                "tasks": [],
                "word_count": 0,
                "engine": self.engine_name,
                "version": self.version
            }

        # Generate an offline summary.
        summary = summarize(
            cleaned_text,
            max_sentences=3
        )

        # Extract possible tasks.
        tasks = extract_tasks(cleaned_text)

        # Detect task priorities.
        tasks = apply_priorities(tasks)

        return {
            "summary": summary,
            "tasks": tasks,
            "word_count": word_count(cleaned_text),
            "engine": self.engine_name,
            "version": self.version
        }


# Create a reusable engine instance.
engine = TaskMindEngine()
