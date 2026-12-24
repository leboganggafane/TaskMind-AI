import pytest

from modules.intelligence.summarizer import (
    summarize,
    score_sentences
)


def test_heading_is_excluded_from_summary():
    note = """Things to do:
    - Renew my driver's licence.
    - Buy groceries on Saturday.
    - Call the dentist when I have time.
    - Submit the electricity meter reading by 2027-01-03.
    - Remember to back up my laptop."""

    result = summarize(note, max_sentences=3)

    assert "Things to do:" not in result
    assert result.strip()
    assert len(result.split(". ")) <= 3


def test_short_heading_is_excluded():
    note = """Project updates:
    The prototype is behind schedule.
    Testing starts next week."""

    result = summarize(note, max_sentences=3)

    assert "Project updates:" not in result
    assert "prototype" in result.lower()


def test_short_text_is_preserved():
    note = "The meeting starts tomorrow. Thabo will send the report."

    result = summarize(note, max_sentences=3)

    assert result == note


def test_empty_text_returns_empty_summary():
    assert summarize("") == ""


def test_zero_max_sentences_raises_error():
    with pytest.raises(ValueError):
        summarize("Some text.", max_sentences=0)


def test_boolean_max_sentences_raises_error():
    with pytest.raises(ValueError):
        summarize("Some text.", max_sentences=True)


def test_non_string_input_raises_error():
    with pytest.raises(TypeError):
        summarize(None)


def test_empty_sentence_scores():
    assert score_sentences([]) == []