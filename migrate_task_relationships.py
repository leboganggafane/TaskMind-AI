
import sqlite3

from modules.config import DB_PATH


def migrate():
    print("Starting TaskMind AI database migration...")

    with sqlite3.connect(DB_PATH) as conn:
        conn.execute("PRAGMA foreign_keys = ON")

        # Create the many-to-many relationship table.
        conn.execute("""
            CREATE TABLE IF NOT EXISTS note_tasks (
                note_id INTEGER NOT NULL,
                task_id INTEGER NOT NULL,
                created_at TEXT NOT NULL DEFAULT CURRENT_TIMESTAMP,

                PRIMARY KEY (note_id, task_id),

                FOREIGN KEY (note_id)
                    REFERENCES notes(id)
                    ON DELETE CASCADE,

                FOREIGN KEY (task_id)
                    REFERENCES tasks(id)
                    ON DELETE CASCADE
            )
        """)

        # Add an index for efficient task lookups.
        conn.execute("""
            CREATE INDEX IF NOT EXISTS idx_note_tasks_task_id
            ON note_tasks(task_id)
        """)

        # Migrate existing task-to-note relationships.
        conn.execute("""
            INSERT OR IGNORE INTO note_tasks (
                note_id,
                task_id
            )
            SELECT note_id, id
            FROM tasks
            WHERE note_id IS NOT NULL
        """)

        # Verify migrated relationships.
        task_count = conn.execute("""
            SELECT COUNT(*)
            FROM tasks
            WHERE note_id IS NOT NULL
        """).fetchone()[0]

        relationship_count = conn.execute("""
            SELECT COUNT(*)
            FROM note_tasks
        """).fetchone()[0]

        missing_relationships = conn.execute("""
            SELECT COUNT(*)
            FROM tasks t
            WHERE t.note_id IS NOT NULL
            AND NOT EXISTS (
                SELECT 1
                FROM note_tasks nt
                WHERE nt.note_id = t.note_id
                AND nt.task_id = t.id
            )
        """).fetchone()[0]

        if missing_relationships != 0:
            raise RuntimeError(
                "Migration verification failed. "
                f"Missing relationships: {missing_relationships}"
            )

        print("\nMigration completed successfully.")
        print("Existing linked tasks:", task_count)
        print("Relationships created:", relationship_count)
        print("Missing relationships:", missing_relationships)


if __name__ == "__main__":
    migrate()
