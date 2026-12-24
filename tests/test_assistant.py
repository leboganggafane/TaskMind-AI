
import pytest

from modules.agents.assistant import OfflineAssistant


@pytest.fixture
def assistant():
    return OfflineAssistant()


@pytest.fixture
def sample_tasks():
    return [
        {
            "id": 1,
            "description": "Prepare the database design",
            "owner": "Sarah",
            "due_date": "2026-12-28",
            "priority": "High",
            "status": "Pending",
            "related_notes": [],
        },
        {
            "id": 2,
            "description": "Complete the homepage",
            "owner": "John",
            "due_date": None,
            "priority": "Medium",
            "status": "Pending",
            "related_notes": [],
        },
        {
            "id": 3,
            "description": "Submit the project documentation",
            "owner": None,
            "due_date": None,
            "priority": "Low",
            "status": "Completed",
            "related_notes": [],
        },
    ]


def test_detect_workload_question(assistant):
    assert assistant._detect_question_type(
        "Summarise my current workload"
    ) == "workload"


def test_detect_focus_question(assistant):
    assert assistant._detect_question_type(
        "What should I focus on?"
    ) == "focus"


def test_detect_owner_question(assistant):
    assert assistant._detect_question_type(
        "Who is responsible for the homepage?"
    ) == "owner"


def test_detect_deadline_question(assistant):
    assert assistant._detect_question_type(
        "Which tasks are due next week?"
    ) == "deadline"


def test_detect_priority_question(assistant):
    assert assistant._detect_question_type(
        "Show high priority tasks"
    ) == "priority"


def test_detect_note_search_question(assistant):
    assert assistant._detect_question_type(
        "Which notes mention database design?"
    ) == "note_search"


def test_task_answer_includes_complete_details(
    assistant,
    sample_tasks
):
    answer = assistant._build_task_answer(
        sample_tasks,
        "tasks"
    )

    assert "Prepare the database design" in answer
    assert "Sarah" in answer
    assert "2026-12-28" in answer
    assert "High" in answer
    assert "Pending" in answer


def test_owner_answer_identifies_responsible_person(
    assistant,
    sample_tasks
):
    answer = assistant._build_task_answer(
        sample_tasks,
        "owner"
    )

    assert "Sarah" in answer
    assert "Prepare the database design" in answer
    assert "John" in answer


def test_priority_answer_includes_task_priority(
    assistant,
    sample_tasks
):
    answer = assistant._build_task_answer(
        sample_tasks,
        "priority"
    )

    assert "High priority" in answer
    assert "Prepare the database design" in answer


def test_empty_question_returns_validation_message(assistant):
    result = assistant.answer_question("   ")

    assert result["answer"] == "Please enter a question."
    assert result["sources"] == []
    assert result["provider"] == "native"
    assert result["fallback_used"] is False


def test_invalid_question_type_raises_error(assistant):
    with pytest.raises(TypeError):
        assistant.answer_question(123)


def test_source_references_are_not_duplicated(assistant):
    tasks = [
        {
            "id": 1,
            "description": "Prepare database",
            "related_notes": [
                {"id": 5, "title": "Planning"},
                {"id": 5, "title": "Planning"},
            ],
        }
    ]

    sources = assistant._format_sources([], tasks)

    assert len(sources) == 2
    assert sources[0] == "Task: Prepare database (ID: 1)"
    assert sources[1] == "Note: Planning (ID: 5)"
