import uuid
import random
from datetime import timedelta

from src.config import ARCHIVED_PROJECT_PROB, START_DATE, END_DATE, PROJECTS_PER_TEAM
from src.utils.dates import random_datetime
from src.scrapers.asana_templates import fetch_asana_templates


# Project types aligned with real Asana usage
PROJECT_TYPES = [
    "sprint",
    "bug_tracking",
    "marketing_campaign",
    "ops_runbook",
    "okr"
]

# Fallback names if scraper yields nothing (defensive programming)
FALLBACK_PROJECT_NAMES = [
    "Sprint Planning",
    "Bug Triage",
    "Product Launch",
    "Marketing Campaign",
    "Customer Onboarding",
    "Infrastructure Improvements"
]


def generate_projects(conn, team_ids):
    """
    Generates realistic Asana projects for each team.

    Project names are sampled from:
    1. Public Asana templates (via scraper, cached)
    2. Fallback enterprise-safe defaults

    This function NEVER fails due to scraping issues.
    """

    # --- Load template names (best-effort) ---
    template_names = fetch_asana_templates()
    if not template_names:
        template_names = FALLBACK_PROJECT_NAMES

    projects = []

    for team_id in team_ids:
        # Different teams have different project volumes
        num_projects = random.randint(*PROJECTS_PER_TEAM)

        for _ in range(num_projects):
            project_id = str(uuid.uuid4())
            created_at = random_datetime(START_DATE, END_DATE)

            project_type = random.choice(PROJECT_TYPES)

            # Start date logic (more realistic)
            if project_type == "sprint":
                start_date = created_at.date()
                due_date = start_date + timedelta(days=random.choice([7, 14, 21]))
            else:
                start_date = created_at.date()
                due_date = None if random.random() < 0.3 else start_date + timedelta(
                    days=random.randint(30, 120)
                )

            is_archived = random.random() < ARCHIVED_PROJECT_PROB

            # Compose realistic project name
            base_name = random.choice(template_names)

            # Add light contextual variation (without LLM)
            if project_type == "sprint":
                name = f"{base_name} – Sprint"
            elif project_type == "bug_tracking":
                name = f"{base_name} – Bug Backlog"
            elif project_type == "marketing_campaign":
                name = f"{base_name} – Campaign"
            elif project_type == "ops_runbook":
                name = f"{base_name} – Ops"
            else:
                name = base_name

            projects.append((
                project_id,
                team_id,
                name,
                project_type,
                is_archived,
                start_date,
                due_date,
                created_at
            ))

    conn.executemany(
        """
        INSERT INTO projects (
            project_id,
            team_id,
            name,
            project_type,
            is_archived,
            start_date,
            due_date,
            created_at
        )
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        """,
        projects
    )

    return [p[0] for p in projects]
