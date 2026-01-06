import uuid

SECTIONS = ["Backlog", "To Do", "In Progress", "Review", "Done"]

def generate_sections(conn, project_ids):
    rows = []
    for pid in project_ids:
        for idx, name in enumerate(SECTIONS):
            rows.append((str(uuid.uuid4()), pid, name, idx))
    conn.executemany(
        "INSERT INTO sections VALUES (?, ?, ?, ?)", rows
    )
