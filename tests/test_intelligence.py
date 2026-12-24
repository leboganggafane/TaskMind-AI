
import pytest

from modules.intelligence.engine import TaskMindEngine
from modules.intelligence.prioritizer import detect_priority
from modules.intelligence.task_extractor import extract_tasks
from modules.intelligence.text_processor import split_sentences


def test_engine_analyses_note():
    engine = TaskMindEngine()
    note = (
        "URGENT: I need to submit my assignment by Friday. "
        "Sarah must prepare the presentation."
    )

    result = engine.analyse_note(note)

    assert result["summary"]
    assert result["word_count"] > 0
    assert len(result["tasks"]) == 2


def test_engine_handles_empty_note():
    engine = TaskMindEngine()

    result = engine.analyse_note("   ")

    assert result["summary"] == ""
    assert result["tasks"] == []
    assert result["word_count"] == 0


def test_task_owner_recognition():
    tasks = extract_tasks("Sarah must prepare the presentation.")

    assert len(tasks) == 1
    assert tasks[0]["owner"] == "Sarah"
    assert tasks[0]["description"] == "prepare the presentation"


def test_team_task_has_no_individual_owner():
    tasks = extract_tasks(
        "The team must complete the testing report."
    )

    assert len(tasks) == 1
    assert tasks[0]["owner"] is None
    assert tasks[0]["description"] == "complete the testing report"


def test_deadline_wording_is_preserved():
    tasks = extract_tasks(
        "I need to submit my assignment by Friday."
    )

    assert tasks[0]["deadline_text"] == "Friday"
    assert tasks[0]["due_date"] is None


def test_priority_detection():
    assert detect_priority("URGENT: Submit the report") == "High"
    assert detect_priority("Prepare the meeting agenda") == "Medium"
    assert detect_priority("Complete this when possible") == "Low"


def test_not_urgent_is_low_priority():
    assert detect_priority("This task is not urgent") == "Low"


def test_explicit_priority_detection():
    assert detect_priority("This is high priority.") == "High"
    assert detect_priority("This is medium priority.") == "Medium"
    assert detect_priority("This is low priority.") == "Low"


def test_three_tasks_are_extracted_correctly():
    engine = TaskMindEngine()

    note = (
        "Meeting with the development team. "
        "Sarah must prepare the database schema by 28 December 2026. "
        "This is high priority. "
        "John must review the homepage design by 29 December 2026. "
        "The team must complete the project testing report by 30 December 2026."
    )

    result = engine.analyse_note(note)
    tasks = result["tasks"]

    assert len(tasks) == 3

    assert tasks[0]["description"] == "prepare the database schema"
    assert tasks[0]["owner"] == "Sarah"
    assert tasks[0]["due_date"] == "2026-12-28"
    assert tasks[0]["priority"] == "High"

    assert tasks[1]["description"] == "review the homepage design"
    assert tasks[1]["owner"] == "John"
    assert tasks[1]["due_date"] == "2026-12-29"
    assert tasks[1]["priority"] == "Medium"

    assert tasks[2]["description"] == "complete the project testing report"
    assert tasks[2]["owner"] is None
    assert tasks[2]["due_date"] == "2026-12-30"
    assert tasks[2]["priority"] == "Medium"


def test_priority_context_does_not_affect_following_task():
    engine = TaskMindEngine()

    note = (
        "Sarah must prepare the database schema. "
        "This is high priority. "
        "John must review the homepage design."
    )

    tasks = engine.analyse_note(note)["tasks"]

    assert len(tasks) == 2
    assert tasks[0]["priority"] == "High"
    assert tasks[1]["priority"] == "Medium"


def test_engine_rejects_invalid_input():
    engine = TaskMindEngine()

    with pytest.raises(TypeError):
        engine.analyse_note(123)


def test_separate_lines_are_split_into_separate_items():
    note = (
        "Things to do:\n"
        "- Renew my driver's licence.\n"
        "- Buy groceries on Saturday.\n"
        "- Call the dentist when I have time.\n"
        "- Submit the electricity meter reading by 2027-01-03.\n"
        "- Remember to back up my laptop."
    )

    sentences = split_sentences(note)

    assert len(sentences) == 6
    assert sentences[0] == "Things to do:"
    assert sentences[1] == "Renew my driver's licence."


def test_standalone_action_items_are_extracted():
    note = (
        "Things to do:\n"
        "- Renew my driver's licence.\n"
        "- Buy groceries on Saturday.\n"
        "- Call the dentist when I have time.\n"
        "- Submit the electricity meter reading by 2027-01-03.\n"
        "- Remember to back up my laptop."
    )

    tasks = extract_tasks(note)

    assert len(tasks) == 5

    descriptions = [
        task["description"] for task in tasks
    ]

    assert descriptions == [
        "Renew my driver's licence",
        "Buy groceries on Saturday",
        "Call the dentist when I have time",
        "Submit the electricity meter reading",
        "back up my laptop",
    ]


def test_personal_note_deadline_is_extracted():
    note = (
        "Submit the electricity meter reading by 2027-01-03."
    )

    tasks = extract_tasks(note)

    assert len(tasks) == 1
    assert tasks[0]["due_date"] == "2027-01-03"
    assert tasks[0]["deadline_text"] == "2027-01-03"


def test_ambiguous_dates_are_not_invented():
    note = (
        "Buy groceries on Saturday.\n"
        "Call the dentist when I have time."
    )

    tasks = extract_tasks(note)

    assert len(tasks) == 2

    for task in tasks:
        assert task["due_date"] is None


def test_completed_activity_is_not_extracted_as_a_task():
    tasks = extract_tasks(
        "Aisha has already completed the initial research."
    )

    assert tasks == []


def test_bullet_markers_are_removed():
    note = (
        "- First task.\n"
        "* Second task.\n"
        "3. Third task."
    )

    sentences = split_sentences(note)

    assert sentences == [
        "First task.",
        "Second task.",
        "Third task.",
    ]
