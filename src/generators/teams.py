import uuid, random
from src.config import START_DATE, END_DATE
from src.utils.dates import random_datetime

TEAM_NAMES = [
    "Core Platform", "Data Infrastructure", "Frontend",
    "Growth Marketing", "Customer Success", "Operations"
]

def generate_teams(conn, org_id):
    teams = []
    for name in TEAM_NAMES:
        tid = str(uuid.uuid4())
        teams.append((
            tid, org_id, name,
            f"{name} team at Ambarish Cloud Systems",
            random_datetime(START_DATE, END_DATE)
        ))
    conn.executemany(
        "INSERT INTO teams VALUES (?, ?, ?, ?, ?)", teams
    )
    return [t[0] for t in teams]

def generate_team_memberships(conn, team_ids, user_ids):
    cur = conn.cursor()

    for team_id in team_ids:
        members = random.sample(
            user_ids,
            random.randint(5, 8)
        )

        for user_id in members:
            joined_at = random_datetime(START_DATE, END_DATE)

            cur.execute(
                """
                INSERT INTO team_memberships (team_id, user_id, joined_at)
                VALUES (?, ?, ?)
                """,
                (team_id, user_id, joined_at)
            )