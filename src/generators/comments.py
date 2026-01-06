import uuid
import random
from datetime import datetime, timedelta

from src.utils.llm_client import render_prompt, generate_text


def generate_comments(conn, task_metadata, user_ids):
    cur = conn.cursor()
    rows = []

    for task_id, task_name, project_type in task_metadata:
        if random.random() < 0.55:
            continue

        # ---- Fetch task creation time (FIXED) ----
        cur.execute(
            "SELECT created_at FROM tasks WHERE task_id = ?", (task_id,)
        )
        task_created_at = datetime.fromisoformat(cur.fetchone()[0])

        prompt = render_prompt(
            "task_comment_user.txt",
            task_name=task_name,
            project_type=project_type,
            author_role=random.choice(["Engineer", "PM", "Marketer"]),
            status=random.choice(["in_progress", "blocked", "completed"]),
        )

        comment_time = task_created_at + timedelta(
            hours=random.randint(1, 72)
        )

        rows.append(
            (
                str(uuid.uuid4()),
                task_id,
                random.choice(user_ids),
                generate_text(
                    prompt,
                    temperature=0.7,
                    fallback="Following up on this task.",
                ),
                comment_time,
                "user_comment",
            )
        )

    conn.executemany(
        "INSERT INTO comments VALUES (?, ?, ?, ?, ?, ?)", rows
    )
