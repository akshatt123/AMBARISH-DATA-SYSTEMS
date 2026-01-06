"""
Lightweight validation report for Asana simulation database.
Read-only. No data mutation.
"""

import sqlite3
from datetime import datetime

DB_PATH = "output/asana_simulation.sqlite"


def fetch_one(cur, query):
    cur.execute(query)
    return cur.fetchone()[0]


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    print("\n===== ASANA SIMULATION VALIDATION REPORT =====\n")

    # ---------- Basic counts ----------
    print(">> Row Counts")
    print(f"Organizations: {fetch_one(cur, 'SELECT COUNT(*) FROM organizations')}")
    print(f"Teams:         {fetch_one(cur, 'SELECT COUNT(*) FROM teams')}")
    print(f"Users:         {fetch_one(cur, 'SELECT COUNT(*) FROM users')}")
    print(f"Projects:      {fetch_one(cur, 'SELECT COUNT(*) FROM projects')}")
    print(f"Tasks:         {fetch_one(cur, 'SELECT COUNT(*) FROM tasks')}")
    print(f"Comments:      {fetch_one(cur, 'SELECT COUNT(*) FROM comments')}")
    print()

    # ---------- Temporal consistency ----------
    print(">> Temporal Consistency Checks")

    invalid_completion = fetch_one(
        cur,
        """
        SELECT COUNT(*) FROM tasks
        WHERE completed = 1 AND completed_at < created_at
        """
    )
    print(f"Tasks completed before creation: {invalid_completion}")

    invalid_due = fetch_one(
        cur,
        """
        SELECT COUNT(*) FROM tasks
        WHERE due_date IS NOT NULL AND due_date < DATE(created_at)
        """
    )
    print(f"Tasks with due_date before creation: {invalid_due}")

    comment_time_violations = fetch_one(
        cur,
        """
        SELECT COUNT(*) FROM comments c
        JOIN tasks t ON c.task_id = t.task_id
        WHERE c.created_at < t.created_at
        """
    )
    print(f"Comments before task creation: {comment_time_violations}")
    print()

    # ---------- Relational integrity ----------
    print(">> Relational Integrity Checks")

    orphan_tasks = fetch_one(
        cur,
        """
        SELECT COUNT(*) FROM tasks
        WHERE project_id NOT IN (SELECT project_id FROM projects)
        """
    )
    print(f"Orphan tasks (invalid project_id): {orphan_tasks}")

    orphan_comments = fetch_one(
        cur,
        """
        SELECT COUNT(*) FROM comments
        WHERE task_id NOT IN (SELECT task_id FROM tasks)
        """
    )
    print(f"Orphan comments (invalid task_id): {orphan_comments}")
    print()

    # ---------- Distribution sanity ----------
    print(">> Distribution Sanity Checks")

    unassigned_pct = fetch_one(
        cur,
        """
        SELECT ROUND(
            100.0 * SUM(CASE WHEN assignee_id IS NULL THEN 1 ELSE 0 END) / COUNT(*),
            2
        )
        FROM tasks
        """
    )
    print(f"Unassigned tasks (%): {unassigned_pct}")

    completed_pct = fetch_one(
        cur,
        """
        SELECT ROUND(
            100.0 * SUM(CASE WHEN completed = 1 THEN 1 ELSE 0 END) / COUNT(*),
            2
        )
        FROM tasks
        """
    )
    print(f"Completed tasks (%): {completed_pct}")

    overdue_tasks = fetch_one(
        cur,
        """
        SELECT COUNT(*) FROM tasks
        WHERE completed = 0 AND due_date IS NOT NULL AND due_date < DATE('now')
        """
    )
    print(f"Overdue tasks (count): {overdue_tasks}")
    print()

    print(">> Validation completed successfully.")
    print("============================================\n")

    conn.close()


if __name__ == "__main__":
    main()
