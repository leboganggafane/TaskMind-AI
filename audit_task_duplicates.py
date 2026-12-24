
from difflib import SequenceMatcher

from modules.database import (
    list_tasks,
    normalise_task_description,
)


def audit_duplicates():
    tasks = list_tasks()
    candidates = []

    print("\nTASKMIND AI - DUPLICATE TASK AUDIT")
    print("=" * 55)
    print(f"Tasks examined: {len(tasks)}")
    print("Database changes: NONE")
    print("=" * 55)

    for i in range(len(tasks)):
        for j in range(i + 1, len(tasks)):

            first = tasks[i]
            second = tasks[j]

            first_description = normalise_task_description(
                first["description"]
            )
            second_description = normalise_task_description(
                second["description"]
            )

            similarity = SequenceMatcher(
                None,
                first_description,
                second_description
            ).ratio()

            if first_description == second_description:
                reason = "Matching normalised descriptions"
            elif similarity >= 0.88:
                reason = f"High wording similarity ({similarity:.0%})"
            else:
                continue

            candidates.append((first, second, reason))

    if not candidates:
        print("\nNo possible duplicate tasks found.")
        return

    print(f"\nPossible duplicate pairs found: {len(candidates)}")

    for number, (first, second, reason) in enumerate(
        candidates, start=1
    ):
        print(f"\nPOSSIBLE DUPLICATE {number}")
        print("-" * 40)

        print(
            f"Task {first['id']}: "
            f"{first['description']}"
        )
        print(
            f"Owner: {first['owner']} | "
            f"Due: {first['due_date']} | "
            f"Priority: {first['priority']}"
        )

        print()

        print(
            f"Task {second['id']}: "
            f"{second['description']}"
        )
        print(
            f"Owner: {second['owner']} | "
            f"Due: {second['due_date']} | "
            f"Priority: {second['priority']}"
        )

        print(f"\nReason: {reason}")

    print("\n" + "=" * 55)
    print("AUDIT COMPLETE - NO TASKS WERE MODIFIED.")
    print("=" * 55)


if __name__ == "__main__":
    audit_duplicates()
