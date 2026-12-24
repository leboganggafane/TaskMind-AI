
from datetime import date

import pytest

from modules.agents.query_engine import TaskQueryEngine


@pytest.fixture
def engine():
    return TaskQueryEngine()


@pytest.fixture
def sample_tasks():
    return [
        {
            "id": 1,
            "description": "Prepare the database design",
            "owner": "Sarah",
            "due_date": "2026-12-28",
            "priority": "Medium",
            "status": "Pending",
        },
        {
            "id": 2,
            "description": "Complete the homepage",
            "owner": "John",
            "due_date": None,
            "priority": "High",
            "status": "Pending",
        },
        {
            "id": 3,
            "description": "Write the project testing report",
            "owner": None,
            "due_date": None,
            "priority": "High",
            "status": "Pending",
        },
        {
            "id": 4,
            "description": "Review the project progress",
            "owner": "Sarah",
            "due_date": "2026-12-30",
            "priority": "Medium",
            "status": "Completed",
        },
    ]


def test_project_is_general_context_not_topic(
    engine, sample_tasks
):
    filters = engine.parse_question(
        "Show all high priority project tasks",
        sample_tasks,
        today=date(2026, 12, 23),
    )

    assert filters["priority"] == "high"
    assert filters["topic"] == []

    results = engine.filter_tasks(
        sample_tasks,
        filters,
        today=date(2026, 12, 23),
    )

    assert {task["id"] for task in results} == {2, 3}


def test_owner_and_status_filters(
    engine, sample_tasks
):
    filters = engine.parse_question(
        "Show Sarah pending tasks",
        sample_tasks,
        today=date(2026, 12, 23),
    )

    results = engine.filter_tasks(
        sample_tasks,
        filters,
        today=date(2026, 12, 23),
    )

    assert [task["id"] for task in results] == [1]


def test_owner_and_topic_filters(
    engine, sample_tasks
):
    filters = engine.parse_question(
        "Show Sarah database tasks",
        sample_tasks,
        today=date(2026, 12, 23),
    )

    results = engine.filter_tasks(
        sample_tasks,
        filters,
        today=date(2026, 12, 23),
    )

    assert [task["id"] for task in results] == [1]


def test_priority_and_status_filters(
    engine, sample_tasks
):
    filters = engine.parse_question(
        "Show high priority pending tasks",
        sample_tasks,
        today=date(2026, 12, 23),
    )

    results = engine.filter_tasks(
        sample_tasks,
        filters,
        today=date(2026, 12, 23),
    )

    assert {task["id"] for task in results} == {2, 3}


def test_next_week_date_range(engine):
    filters = engine.parse_question(
        "Show tasks due next week",
        today=date(2026, 12, 23),
    )

    date_range = filters["date_range"]

    assert date_range["type"] == "next_week"
    assert date_range["start"] == date(2026, 12, 28)
    assert date_range["end"] == date(2027, 1, 3)


def test_next_week_filters_tasks(
    engine, sample_tasks
):
    filters = engine.parse_question(
        "Show tasks due next week",
        sample_tasks,
        today=date(2026, 12, 23),
    )

    results = engine.filter_tasks(
        sample_tasks,
        filters,
        today=date(2026, 12, 23),
    )

    assert [task["id"] for task in results] == [1, 4]


def test_overdue_excludes_completed_tasks(
    engine, sample_tasks
):
    tasks = [
        {
            "id": 5,
            "description": "Submit report",
            "owner": "John",
            "due_date": "2026-12-20",
            "priority": "High",
            "status": "Pending",
        },
        {
            "id": 6,
            "description": "Finish old report",
            "owner": "Sarah",
            "due_date": "2026-12-19",
            "priority": "Medium",
            "status": "Completed",
        },
    ]

    filters = engine.parse_question(
        "Show overdue tasks",
        tasks,
        today=date(2026, 12, 23),
    )

    results = engine.filter_tasks(
        tasks,
        filters,
        today=date(2026, 12, 23),
    )

    assert [task["id"] for task in results] == [5]


def test_invalid_question_type(engine):
    with pytest.raises(TypeError):
        engine.parse_question(123)


def test_empty_task_list(engine):
    filters = engine.parse_question(
        "Show all high priority project tasks",
        [],
        today=date(2026, 12, 23),
    )

    results = engine.filter_tasks(
        [],
        filters,
        today=date(2026, 12, 23),
    )

    assert results == []
