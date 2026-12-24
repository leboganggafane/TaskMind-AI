
import pytest

from modules.agents.controller import AgentController


def test_empty_question_returns_native_response():
    agent = AgentController()

    result = agent.answer_question("   ")

    assert result["answer"] == "Please enter a question."
    assert result["sources"] == []
    assert result["provider"] == "native"
    assert result["fallback_used"] is False


def test_invalid_provider_is_rejected():
    agent = AgentController()

    with pytest.raises(ValueError):
        agent.answer_question(
            "What should I do?",
            provider="invalid"
        )


def test_non_string_question_is_rejected():
    agent = AgentController()

    with pytest.raises(TypeError):
        agent.answer_question(123)


def test_native_provider_returns_sources(monkeypatch):
    from modules.agents import controller as controller_module

    expected = {
        "answer": "You should prepare the report.",
        "sources": ["Task: Prepare report (ID: 1)"],
        "provider": "native",
        "fallback_used": False
    }

    monkeypatch.setattr(
        controller_module.offline_assistant,
        "answer_question",
        lambda question: expected
    )

    agent = AgentController()
    result = agent.answer_question(
        "What should I do?",
        provider="native"
    )

    assert result == expected


def test_native_provider_handles_empty_note():
    agent = AgentController()

    result = agent.analyse_note(
        "",
        provider="native"
    )

    assert result["provider"] == "native"
    assert result["fallback_used"] is False


def test_invalid_note_input_is_rejected():
    agent = AgentController()

    with pytest.raises(TypeError):
        agent.analyse_note(123)


def test_invalid_analysis_provider_is_rejected():
    agent = AgentController()

    with pytest.raises(ValueError):
        agent.analyse_note(
            "Prepare the project report.",
            provider="invalid"
        )


def test_gemini_success_uses_native_sources(monkeypatch):
    from modules.agents import controller as controller_module

    monkeypatch.setattr(
        controller_module,
        "GEMINI_API_KEY",
        "test-api-key"
    )

    monkeypatch.setattr(
        controller_module.memory,
        "retrieve_context",
        lambda question: "Saved task context"
    )

    monkeypatch.setattr(
        controller_module.gemini_ask_about_context,
        "unused",
        None,
        raising=False
    )

    monkeypatch.setattr(
        controller_module,
        "gemini_ask_about_context",
        lambda question, context: "Gemini answer."
    )

    monkeypatch.setattr(
        controller_module.offline_assistant,
        "answer_question",
        lambda question: {
            "answer": "Native answer.",
            "sources": ["Task: Prepare report (ID: 1)"],
            "provider": "native",
            "fallback_used": False
        }
    )

    agent = AgentController()
    result = agent.answer_question(
        "What should I do?",
        provider="gemini"
    )

    assert result["answer"] == "Gemini answer."
    assert result["sources"] == [
        "Task: Prepare report (ID: 1)"
    ]
    assert result["provider"] == "gemini"
    assert result["fallback_used"] is False


def test_gemini_failure_uses_native_fallback(monkeypatch):
    from modules.agents import controller as controller_module

    monkeypatch.setattr(
        controller_module,
        "GEMINI_API_KEY",
        "test-api-key"
    )

    monkeypatch.setattr(
        controller_module.memory,
        "retrieve_context",
        lambda question: "Saved task context"
    )

    monkeypatch.setattr(
        controller_module,
        "gemini_ask_about_context",
        lambda question, context: (_ for _ in ()).throw(
            RuntimeError("Gemini unavailable")
        )
    )

    monkeypatch.setattr(
        controller_module.offline_assistant,
        "answer_question",
        lambda question: {
            "answer": "Native fallback answer.",
            "sources": ["Task: Prepare report (ID: 1)"],
            "provider": "native",
            "fallback_used": False
        }
    )

    agent = AgentController()
    result = agent.answer_question(
        "What should I do?",
        provider="gemini"
    )

    assert result["answer"] == "Native fallback answer."
    assert result["provider"] == "native"
    assert result["fallback_used"] is True


def test_gemini_empty_response_uses_native_fallback(monkeypatch):
    from modules.agents import controller as controller_module

    monkeypatch.setattr(
        controller_module,
        "GEMINI_API_KEY",
        "test-api-key"
    )

    monkeypatch.setattr(
        controller_module.memory,
        "retrieve_context",
        lambda question: "Saved task context"
    )

    monkeypatch.setattr(
        controller_module,
        "gemini_ask_about_context",
        lambda question, context: "   "
    )

    monkeypatch.setattr(
        controller_module.offline_assistant,
        "answer_question",
        lambda question: {
            "answer": "Native fallback answer.",
            "sources": ["Task: Prepare report (ID: 1)"],
            "provider": "native",
            "fallback_used": False
        }
    )

    agent = AgentController()
    result = agent.answer_question(
        "What should I do?",
        provider="gemini"
    )

    assert result["answer"] == "Native fallback answer."
    assert result["provider"] == "native"
    assert result["fallback_used"] is True


def test_gemini_analysis_failure_uses_native_engine(monkeypatch):
    from modules.agents import controller as controller_module

    monkeypatch.setattr(
        controller_module,
        "GEMINI_API_KEY",
        "test-api-key"
    )

    monkeypatch.setattr(
        controller_module,
        "gemini_analyse_note",
        lambda note_text: (_ for _ in ()).throw(
            RuntimeError("Gemini unavailable")
        )
    )

    agent = AgentController()
    result = agent.analyse_note(
        "Prepare the project report.",
        provider="gemini"
    )

    assert result["provider"] == "native"
    assert result["fallback_used"] is True
    assert "fallback_reason" in result
    assert isinstance(result["summary"], str)
    assert isinstance(result["tasks"], list)
