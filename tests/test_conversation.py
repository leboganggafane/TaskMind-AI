
import pytest

from modules.agents.conversation import ConversationMemory


@pytest.fixture
def memory():
    return ConversationMemory(timeout_seconds=1800)


def test_new_conversation_has_empty_context(memory):
    assert memory.get_context("session-1") == {}


def test_context_is_saved_and_retrieved(memory):
    context = {
        "owner": "Sarah",
        "priority": "high",
    }

    memory.set_context("session-1", context)

    assert memory.get_context("session-1") == context


def test_conversations_are_isolated(memory):
    memory.set_context("session-1", {"owner": "Sarah"})
    memory.set_context("session-2", {"owner": "John"})

    assert memory.get_context("session-1") == {
        "owner": "Sarah"
    }

    assert memory.get_context("session-2") == {
        "owner": "John"
    }


def test_reset_only_clears_selected_conversation(memory):
    memory.set_context("session-1", {"owner": "Sarah"})
    memory.set_context("session-2", {"owner": "John"})

    memory.reset("session-1")

    assert memory.get_context("session-1") == {}
    assert memory.get_context("session-2") == {
        "owner": "John"
    }


def test_context_uses_independent_copies(memory):
    original = {"owner": "Sarah"}

    memory.set_context("session-1", original)

    original["owner"] = "John"

    retrieved = memory.get_context("session-1")
    assert retrieved["owner"] == "Sarah"

    retrieved["owner"] = "Alex"

    assert memory.get_context("session-1")["owner"] == "Sarah"


def test_expired_context_is_removed(memory, monkeypatch):
    current_time = [100.0]

    monkeypatch.setattr(
        "modules.agents.conversation.time.monotonic",
        lambda: current_time[0],
    )

    memory.set_context("session-1", {"owner": "Sarah"})

    current_time[0] += 1800

    assert memory.get_context("session-1") == {}


def test_clear_expired_removes_only_expired_contexts(
    memory,
    monkeypatch,
):
    current_time = [100.0]

    monkeypatch.setattr(
        "modules.agents.conversation.time.monotonic",
        lambda: current_time[0],
    )

    memory.set_context("session-1", {"owner": "Sarah"})

    current_time[0] += 1000

    memory.set_context("session-2", {"owner": "John"})

    current_time[0] += 801

    removed = memory.clear_expired()

    assert removed == 1
    assert memory.get_context("session-1") == {}
    assert memory.get_context("session-2") == {
        "owner": "John"
    }


def test_invalid_conversation_id_is_rejected(memory):
    with pytest.raises(ValueError):
        memory.get_context("")


def test_non_dictionary_context_is_rejected(memory):
    with pytest.raises(TypeError):
        memory.set_context("session-1", "Sarah")


def test_invalid_timeout_is_rejected():
    with pytest.raises(ValueError):
        ConversationMemory(timeout_seconds=0)


def test_conversation_count(memory):
    memory.set_context("session-1", {"owner": "Sarah"})
    memory.set_context("session-2", {"owner": "John"})

    assert memory.conversation_count() == 2
