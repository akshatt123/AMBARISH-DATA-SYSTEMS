import uuid
import random

FIELDS = [
    ("Priority", "enum", "P0,P1,P2,P3"),
    ("Story Points", "number", None)
]

def generate_custom_fields(conn, project_ids, task_ids):
    defs = []
    values = []

    for pid in project_ids:
        for name, ftype, allowed in FIELDS:
            fid = str(uuid.uuid4())
            defs.append((fid, name, ftype, pid, allowed))
            for tid in random.sample(task_ids, k=min(10, len(task_ids))):
                values.append((tid, fid, random.choice(["P1", "P2", "P3"])))

    conn.executemany(
        "INSERT INTO custom_field_definitions VALUES (?, ?, ?, ?, ?)", defs
    )
    conn.executemany(
        "INSERT INTO custom_field_values VALUES (?, ?, ?)", values
    )
