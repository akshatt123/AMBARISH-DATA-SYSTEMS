import sqlite3
import uuid
from datetime import datetime

from src.config import DB_PATH, ORG_NAME, ORG_DOMAIN, NUM_USERS
from src.generators import (
    users,
    teams,
    projects,
    sections,
    tasks,
    comments,
    custom_fields,
    tags_attachments,
)


def main():
    conn = sqlite3.connect(DB_PATH)
    cur = conn.cursor()

    # ---- Apply schema ----
    with open("schema.sql") as f:
        cur.executescript(f.read())

    # ---- Organization ----
    org_id = str(uuid.uuid4())
    cur.execute(
        "INSERT INTO organizations VALUES (?, ?, ?, ?)",
        (org_id, ORG_NAME, ORG_DOMAIN, datetime.now()),
    )
    conn.commit()

    # ---- Teams & Users ----
    team_ids = teams.generate_teams(conn, org_id)
    user_ids = users.generate_users(conn, org_id, NUM_USERS)
    conn.commit()

    # ---- Team Memberships  ----
    teams.generate_team_memberships(conn, team_ids, user_ids)
    conn.commit()

    # ---- Projects ----
    projects.generate_projects(conn, team_ids)
    conn.commit()

    projects_data = cur.execute(
        "SELECT project_id, project_type, name FROM projects"
    ).fetchall()

    # ---- Sections ----
    sections.generate_sections(conn, [p[0] for p in projects_data])
    conn.commit()

    section_rows = cur.execute(
        "SELECT section_id, project_id FROM sections"
    ).fetchall()

    sections_by_project = {}
    for sid, pid in section_rows:
        sections_by_project.setdefault(pid, []).append(sid)

    # ---- Tasks ----
    tasks.generate_tasks(conn, projects_data, sections_by_project, user_ids)
    conn.commit()

    # ---- Comments ----
    task_metadata = cur.execute(
        """
        SELECT t.task_id, t.name, p.project_type
        FROM tasks t
        JOIN projects p ON t.project_id = p.project_id
        """
    ).fetchall()

    comments.generate_comments(conn, task_metadata, user_ids)
    conn.commit()

    # ---- Custom Fields ----
    task_ids = [r[0] for r in cur.execute("SELECT task_id FROM tasks")]
    custom_fields.generate_custom_fields(
        conn, [p[0] for p in projects_data], task_ids
    )
    conn.commit()

    # ---- Tags ----
    tag_ids = tags_attachments.generate_tags(conn)
    tags_attachments.generate_task_tags(conn, task_ids, tag_ids)
    conn.commit()

    conn.close()


if __name__ == "__main__":
    main()
