
import pytest

from modules.agents.conversation_handler import (
    ConversationalAssistant,
)


@pytest.fixture
def setup_assistant(monkeypatch):
    assistant = ConversationalAssistant()

    assistant.reset_conversation("test-session")

    sample_tasks = [
        {
            "id": 101,
            "description": "Prepare database design",
            "owner": "Sarah",
            "priority": "High",
            "status": "pending",
            "due_date": "2026-12-24",
            "related_notes": [],
        },
        {
            "id": 102,
            "description": "Review database documentation",
            "owner": "Sarah",
            "priority": "Low",
            "status": "pending",
            "due_date": "2026-12-28",
            "related_notes": [],
        },
        {
            "id": 103,
            "description": "Complete homepage design",
            "owner": "John",
            "priority": "High",
            "status": "pending",
            "due_date": "2026-12-26",
            "related_notes": [],
        },
    ]

    monkeypatch.setattr(
        "modules.agents.conversation_handler.list_tasks",
        lambda: sample_tasks,
    )

    yield assistant

    assistant.reset_conversation("test-session")


def test_first_question_stores_owner_filter(setup_assistant):
    result = setup_assistant.answer_question(
        "Show tasks assigned to Sarah",
        "test-session",
    )

    assert "Prepare database design" in result["answer"]
    assert "Review database documentation" in result["answer"]
    assert "Complete homepage design" not in result["answer"]

    assert result["conversation_context"]["owner"] == "Sarah"


def test_follow_up_adds_priority_filter(setup_assistant):
    setup_assistant.answer_question(
        "Show tasks assigned to Sarah",
        "test-session",
    )

    result = setup_assistant.answer_question(
        "Which ones are high priority?",
        "test-session",
    )

    assert "Prepare database design" in result["answer"]
    assert "Review database documentation" not in result["answer"]
    assert result["conversation_context"]["owner"] == "Sarah"
    assert result["conversation_context"]["priority"] == "high"


def test_follow_up_retains_previous_filters(setup_assistant):
    setup_assistant.answer_question(
        "Show tasks assigned to Sarah",
        "test-session",
    )

    setup_assistant.answer_question(
        "Which ones are high priority?",
        "test-session",
    )

    result = setup_assistant.answer_question(
        "When are they due?",
        "test-session",
    )

    assert "Prepare database design" in result["answer"]
    assert result["conversation_context"]["owner"] == "Sarah"
    assert result["conversation_context"]["priority"] == "high"


def test_follow_up_can_change_owner(setup_assistant):
    setup_assistant.answer_question(
        "Show tasks assigned to Sarah",
        "test-session",
    )

    setup_assistant.answer_question(
        "Which ones are high priority?",
        "test-session",
    )

    result = setup_assistant.answer_question(
        "Show John's tasks instead",
        "test-session",
    )

    assert "Complete homepage design" in result["answer"]
    assert "Prepare database design" not in result["answer"]
    assert result["conversation_context"]["owner"] == "John"
    assert result["conversation_context"]["priority"] == "high"


def test_separate_sessions_do_not_share_context(setup_assistant):
    setup_assistant.answer_question(
        "Show tasks assigned to Sarah",
        "session-one",
    )

    result = setup_assistant.answer_question(
        "Show all high priority tasks",
        "session-two",
    )

    assert "Complete homepage design" in result["answer"]
    assert result["conversation_context"]["owner"] is None


def test_reset_clears_conversation(setup_assistant):
    setup_assistant.answer_question(
        "Show tasks assigned to Sarah",
        "test-session",
    )

    setup_assistant.reset_conversation("test-session")

    assert (
        setup_assistant.conversations.get_context("test-session")
        == {}
    )


def test_invalid_question_is_rejected(setup_assistant):
    with pytest.raises(TypeError):
        setup_assistant.answer_question(
            123,
            "test-session",
        )


def test_empty_question_returns_validation_message(setup_assistant):
    result = setup_assistant.answer_question(
        "",
        "test-session",
    )

    assert result["answer"] == "Please enter a question."
