
import sqlite3
import re
from datetime import date, datetime

from modules.config import DB_PATH


# --------------------------------------------------
# DATABASE CONNECTION
# --------------------------------------------------

def get_connection():
    DB_PATH.parent.mkdir(parents=True, exist_ok=True)

    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    conn.execute("PRAGMA foreign_keys = ON")

    return conn


# --------------------------------------------------
# DATABASE INITIALISATION
# --------------------------------------------------

def init_db():
    with get_connection() as conn:

        conn.executescript("""
        CREATE TABLE IF NOT EXISTS notes (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            title TEXT NOT NULL,
            content TEXT NOT NULL,
            summary TEXT,
            created_at TEXT NOT NULL,
            updated_at TEXT NOT NULL
        );

        CREATE TABLE IF NOT EXISTS tasks (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            note_id INTEGER,
            description TEXT NOT NULL,
            owner TEXT,
            due_date TEXT,
            priority TEXT NOT NULL DEFAULT 'Medium'
                CHECK(priority IN ('High','Medium','Low')),
            status TEXT NOT NULL DEFAULT 'Pending'
                CHECK(status IN ('Pending','Completed')),
            created_at TEXT NOT NULL,
            FOREIGN KEY(note_id)
                REFERENCES notes(id)
                ON DELETE SET NULL
        );

        CREATE INDEX IF NOT EXISTS idx_tasks_status
        ON tasks(status);

        CREATE INDEX IF NOT EXISTS idx_tasks_due_date
        ON tasks(due_date);

        CREATE TABLE IF NOT EXISTS note_tasks (
            note_id INTEGER NOT NULL,
            task_id INTEGER NOT NULL,
            created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

            PRIMARY KEY (note_id, task_id),

            FOREIGN KEY(note_id)
                REFERENCES notes(id)
                ON DELETE CASCADE,

            FOREIGN KEY(task_id)
                REFERENCES tasks(id)
                ON DELETE CASCADE
        );

        CREATE INDEX IF NOT EXISTS idx_note_tasks_task_id
        ON note_tasks(task_id);
        """)

        # Safely migrate any relationships not yet recorded.
        conn.execute("""
            INSERT OR IGNORE INTO note_tasks (
                note_id,
                task_id
            )
            SELECT note_id, id
            FROM tasks
            WHERE note_id IS NOT NULL
        """)


# --------------------------------------------------
# NOTE MANAGEMENT
# --------------------------------------------------

def create_note(title, content):
    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        cur = conn.execute(
            """
            INSERT INTO notes (
                title,
                content,
                created_at,
                updated_at
            )
            VALUES (?, ?, ?, ?)
            """,
            (
                title.strip() or "Untitled note",
                content.strip(),
                now,
                now,
            ),
        )

        return cur.lastrowid


def list_notes():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM notes
            ORDER BY updated_at DESC
        """).fetchall()

        return [dict(row) for row in rows]


def get_note(note_id):
    with get_connection() as conn:
        row = conn.execute("""
            SELECT *
            FROM notes
            WHERE id = ?
        """, (note_id,)).fetchone()

        return dict(row) if row else None


def update_note(note_id, title, content):
    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        conn.execute("""
            UPDATE notes
            SET title = ?,
                content = ?,
                updated_at = ?
            WHERE id = ?
        """, (
            title.strip() or "Untitled note",
            content.strip(),
            now,
            note_id,
        ))


def save_note_summary(note_id, summary):
    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:
        conn.execute("""
            UPDATE notes
            SET summary = ?,
                updated_at = ?
            WHERE id = ?
        """, (summary, now, note_id))


def delete_note(note_id):
    with get_connection() as conn:
        # Remove note relationships first.
        conn.execute("""
            DELETE FROM note_tasks
            WHERE note_id = ?
        """, (note_id,))

        # Preserve tasks while removing the note.
        conn.execute("""
            UPDATE tasks
            SET note_id = NULL
            WHERE note_id = ?
        """, (note_id,))

        conn.execute("""
            DELETE FROM notes
            WHERE id = ?
        """, (note_id,))


# --------------------------------------------------
# TASK NORMALISATION
# --------------------------------------------------

def normalise_task_description(description):
    """
    Generate a comparison version of a description.
    The original task description remains unchanged.
    """

    value = str(description).casefold().strip()

    value = re.sub(
        r"\b(urgent|urgently|asap|immediately)\b",
        "",
        value
    )

    value = re.sub(
        r"\b(today|tomorrow|tonight|next week|"
        r"this week|next month|this month|"
        r"next year|this year)\b",
        "",
        value
    )

    value = re.sub(r"[^\w\s]", "", value)
    value = re.sub(r"\s+", " ", value)

    return value.strip()


def _normalise_owner(owner):
    return (owner or "").strip().casefold()


def _task_matches(existing, candidate):
    return (
        normalise_task_description(existing["description"])
        == normalise_task_description(candidate["description"])
        and _normalise_owner(existing["owner"])
        == _normalise_owner(candidate["owner"])
        and (existing["due_date"] or None)
        == (candidate["due_date"] or None)
    )


# --------------------------------------------------
# TASK MANAGEMENT
# --------------------------------------------------

def create_tasks_detailed(tasks, note_id=None):
    """
    Save tasks using global duplicate detection.

    New task:
        Creates a task record.

    Existing task:
        Links it to the new note.

    Existing relationship:
        Does not create another relationship.

    Returns counts for all three outcomes.
    """

    result = {
        "created": 0,
        "linked": 0,
        "already_linked": 0,
    }

    now = datetime.now().isoformat(timespec="seconds")

    with get_connection() as conn:

        if note_id is not None:
            note_exists = conn.execute("""
                SELECT id
                FROM notes
                WHERE id = ?
            """, (note_id,)).fetchone()

            if note_exists is None:
                raise ValueError(
                    f"Note {note_id} does not exist."
                )

        existing_tasks = conn.execute("""
            SELECT id, description, owner, due_date
            FROM tasks
        """).fetchall()

        existing_tasks = [
            dict(row) for row in existing_tasks
        ]

        for task in tasks:

            description = str(
                task.get("description", "")
            ).strip()

            if not description:
                continue

            candidate = {
                "description": description,
                "owner": task.get("owner"),
                "due_date": task.get("due_date") or None,
            }

            if not normalise_task_description(description):
                continue

            match = next(
                (
                    existing
                    for existing in existing_tasks
                    if _task_matches(existing, candidate)
                ),
                None
            )

            if match:

                task_id = match["id"]

                if note_id is not None:

                    relationship = conn.execute("""
                        SELECT 1
                        FROM note_tasks
                        WHERE note_id = ?
                        AND task_id = ?
                    """, (note_id, task_id)).fetchone()

                    if relationship:
                        result["already_linked"] += 1
                    else:
                        conn.execute("""
                            INSERT INTO note_tasks (
                                note_id,
                                task_id
                            )
                            VALUES (?, ?)
                        """, (note_id, task_id))

                        result["linked"] += 1

                else:
                    result["already_linked"] += 1

                continue

            cur = conn.execute("""
                INSERT INTO tasks (
                    note_id,
                    description,
                    owner,
                    due_date,
                    priority,
                    status,
                    created_at
                )
                VALUES (?, ?, ?, ?, ?, 'Pending', ?)
            """, (
                note_id,
                description,
                candidate["owner"],
                candidate["due_date"],
                task.get("priority", "Medium"),
                now,
            ))

            task_id = cur.lastrowid

            if note_id is not None:
                conn.execute("""
                    INSERT INTO note_tasks (
                        note_id,
                        task_id
                    )
                    VALUES (?, ?)
                """, (note_id, task_id))

            existing_tasks.append({
                "id": task_id,
                **candidate,
            })

            result["created"] += 1

    return result


def create_tasks(tasks, note_id=None):
    """
    Backward-compatible interface.

    Returns the number of newly created tasks,
    as expected by the existing application.
    """

    result = create_tasks_detailed(tasks, note_id)

    return result["created"]


def list_tasks():
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT *
            FROM tasks
            ORDER BY
                CASE priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    ELSE 3
                END,
                due_date
        """).fetchall()

        return [dict(row) for row in rows]


def list_tasks_for_note(note_id):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT t.*
            FROM tasks t
            INNER JOIN note_tasks nt
                ON nt.task_id = t.id
            WHERE nt.note_id = ?
            ORDER BY
                CASE t.priority
                    WHEN 'High' THEN 1
                    WHEN 'Medium' THEN 2
                    ELSE 3
                END,
                t.due_date
        """, (note_id,)).fetchall()

        return [dict(row) for row in rows]


def get_task_notes(task_id):
    with get_connection() as conn:
        rows = conn.execute("""
            SELECT n.*
            FROM notes n
            INNER JOIN note_tasks nt
                ON nt.note_id = n.id
            WHERE nt.task_id = ?
            ORDER BY n.updated_at DESC
        """, (task_id,)).fetchall()

        return [dict(row) for row in rows]


def update_task(task_id, **fields):
    allowed = {
        "description",
        "owner",
        "due_date",
        "priority",
        "status",
    }

    updates = {
        key: value
        for key, value in fields.items()
        if key in allowed
    }

    if not updates:
        return

    sql = ", ".join(
        f"{key} = ?"
        for key in updates
    )

    values = tuple(updates.values()) + (task_id,)

    with get_connection() as conn:
        conn.execute(f"""
            UPDATE tasks
            SET {sql}
            WHERE id = ?
        """, values)


def delete_task(task_id):
    with get_connection() as conn:
        conn.execute("""
            DELETE FROM tasks
            WHERE id = ?
        """, (task_id,))


# --------------------------------------------------
# DASHBOARD STATISTICS
# --------------------------------------------------

def dashboard_stats():
    tasks = list_tasks()

    today = date.today().isoformat()

    pending = [
        task
        for task in tasks
        if task["status"] == "Pending"
    ]

    completed = [
        task
        for task in tasks
        if task["status"] == "Completed"
    ]

    overdue = [
        task
        for task in pending
        if task["due_date"] is not None
        and task["due_date"] != ""
        and task["due_date"] < today
    ]

    return {
        "total": len(tasks),
        "pending": len(pending),
        "completed": len(completed),
        "overdue": len(overdue),
    }
