import uuid
import random


def generate_tags(conn):
    """
    Inserts a fixed set of realistic tags.
    Schema: tags(tag_id, name)
    """
    cur = conn.cursor()

    tag_names = [
        "backend",
        "frontend",
        "urgent",
        "security",
        "customer-impact",
    ]

    rows = []
    tag_ids = []

    for name in tag_names:
        tag_id = str(uuid.uuid4())
        tag_ids.append(tag_id)
        rows.append((tag_id, name))

    cur.executemany(
        "INSERT INTO tags VALUES (?, ?)",
        rows
    )

    return tag_ids


def generate_task_tags(conn, task_ids, tag_ids):
    """
    Assigns tags to ~30% of tasks.
    Schema: task_tags(task_id, tag_id)
    """
    if not tag_ids:
        return

    cur = conn.cursor()
    rows = []

    for task_id in task_ids:
        if random.random() < 0.3:
            rows.append(
                (task_id, random.choice(tag_ids))
            )

    cur.executemany(
        "INSERT INTO task_tags VALUES (?, ?)",
        rows
    )
