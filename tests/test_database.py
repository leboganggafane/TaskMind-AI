
import pytest
from modules import database


@pytest.fixture(autouse=True)
def isolated_db(tmp_path, monkeypatch):
    monkeypatch.setattr(database, "DB_PATH", tmp_path / "test.db")
    database.init_db()


def test_note_create_read_update_delete():
    note_id = database.create_note("Meeting", "Send proposal")

    note = database.get_note(note_id)
    assert note["title"] == "Meeting"

    database.update_note(note_id, "Updated", "Revised content")
    assert database.get_note(note_id)["title"] == "Updated"

    database.delete_note(note_id)
    assert database.get_note(note_id) is None


def test_task_lifecycle_and_stats():
    note_id = database.create_note("Work", "Finish report")

    database.create_tasks(
        [{"description": "Finish report", "priority": "High"}],
        note_id,
    )

    task = database.list_tasks()[0]
    assert task["status"] == "Pending"

    database.update_task(task["id"], status="Completed")
    assert database.dashboard_stats()["completed"] == 1

    database.delete_task(task["id"])
    assert database.dashboard_stats()["total"] == 0


def test_existing_task_is_linked_across_notes():
    first_note = database.create_note("First meeting", "Prepare database")
    second_note = database.create_note("Second meeting", "Database follow-up")

    task = {
        "description": "Prepare the database design",
        "owner": "Sarah",
        "due_date": "2026-12-28",
        "priority": "Medium",
    }

    first_result = database.create_tasks_detailed(
        [task],
        note_id=first_note,
    )

    second_result = database.create_tasks_detailed(
        [task],
        note_id=second_note,
    )

    assert first_result["created"] == 1
    assert first_result["linked"] == 0

    assert second_result["created"] == 0
    assert second_result["linked"] == 1

    assert len(database.list_tasks()) == 1

    linked_tasks = database.list_tasks_for_note(second_note)
    assert len(linked_tasks) == 1
    assert linked_tasks[0]["description"] == task["description"]


def test_repeated_task_linking_is_idempotent():
    first_note = database.create_note("First note", "Prepare database")
    second_note = database.create_note("Second note", "Database update")

    task = {
        "description": "Prepare the database design",
        "owner": "Sarah",
        "due_date": "2026-12-28",
        "priority": "Medium",
    }

    database.create_tasks_detailed([task], note_id=first_note)

    first_link = database.create_tasks_detailed(
        [task],
        note_id=second_note,
    )

    second_link = database.create_tasks_detailed(
        [task],
        note_id=second_note,
    )

    assert first_link["linked"] == 1
    assert second_link["already_linked"] == 1

    assert len(database.list_tasks()) == 1
    assert len(database.list_tasks_for_note(second_note)) == 1


def test_deleting_note_preserves_task_and_removes_relationship():
    first_note = database.create_note("Original note", "Prepare database")
    second_note = database.create_note("Related note", "Database follow-up")

    task = {
        "description": "Prepare the database design",
        "owner": "Sarah",
        "due_date": "2026-12-28",
        "priority": "Medium",
    }

    database.create_tasks_detailed([task], note_id=first_note)
    database.create_tasks_detailed([task], note_id=second_note)

    task_id = database.list_tasks()[0]["id"]

    database.delete_note(second_note)

    assert len(database.list_tasks()) == 1
    assert database.list_tasks()[0]["id"] == task_id

    remaining_notes = database.get_task_notes(task_id)

    assert len(remaining_notes) == 1
    assert remaining_notes[0]["id"] == first_note

    assert database.list_tasks_for_note(second_note) == []


def test_task_can_be_retrieved_from_multiple_notes():
    first_note = database.create_note("Planning", "Prepare database")
    second_note = database.create_note("Progress review", "Database progress")

    task = {
        "description": "Prepare the database design",
        "owner": "Sarah",
        "due_date": "2026-12-28",
        "priority": "Medium",
    }

    database.create_tasks_detailed([task], note_id=first_note)
    database.create_tasks_detailed([task], note_id=second_note)

    task_id = database.list_tasks()[0]["id"]

    related_notes = database.get_task_notes(task_id)

    related_note_ids = {note["id"] for note in related_notes}

    assert related_note_ids == {first_note, second_note}
