import uuid
import random
from datetime import datetime, timedelta

from src.utils.dates import random_datetime, completion_time
from src.utils.llm_client import render_prompt, generate_text
from src.config import (
    START_DATE,
    END_DATE,
    UNASSIGNED_TASK_PROB,
    TASKS_PER_PROJECT,
)


def _select_task_name_prompt(project_type):
    if project_type == "marketing_campaign":
        return "task_name_marketing.txt", 0.35
    elif project_type == "ops_runbook":
        return "task_name_ops.txt", 0.3
    else:
        return "task_name_engineering.txt", 0.25


def _select_task_description_prompt(project_type):
    if project_type == "marketing_campaign":
        return "task_description_marketing.txt", 0.65
    elif project_type == "ops_runbook":
        return "task_description_ops.txt", 0.5
    else:
        return "task_description_engineering.txt", 0.6


def _completion_probability(project_type, created_at):
    now = datetime.now()

    if project_type == "sprint":
        prob = 0.75
    elif project_type == "bug_tracking":
        prob = 0.65
    else:
        prob = 0.45

    age_days = (now - created_at).days
    if age_days < 7:
        prob *= 0.4

    return prob


def generate_tasks(conn, projects, sections_by_project, user_ids):
    tasks = []
    now = datetime.now()

    for project_id, project_type, project_name in projects:
        for _ in range(random.randint(*TASKS_PER_PROJECT)):
            task_id = str(uuid.uuid4())
            created_at = random_datetime(START_DATE, END_DATE)

            # ---- Completion logic (FIXED) ----
            completed = random.random() < _completion_probability(
                project_type, created_at
            )
            completed_at = completion_time(created_at) if completed else None

            # ---- Due date logic (FIXED: overdue tasks) ----
            if random.random() < 0.05:
                # overdue task
                due_date = created_at - timedelta(days=random.randint(1, 14))
            else:
                due_date = created_at + timedelta(days=random.randint(3, 45))

            # ---- Task Name ----
            name_prompt_file, name_temp = _select_task_name_prompt(project_type)
            name_prompt = render_prompt(
                name_prompt_file,
                project_name=project_name,
                section_name="To Do",
                component="core-service",
                priority=random.choice(["P0", "P1", "P2"]),
            )
            task_name = generate_text(
                name_prompt,
                name_temp,
                fallback=f"{project_name} - implementation task",
            )

            # ---- Task Description ----
            desc_prompt_file, desc_temp = _select_task_description_prompt(project_type)
            common_params = {
                "task_name": task_name,
                "project_name": project_name,
                "priority": random.choice(["P0", "P1", "P2"]),
                "role": "Engineer",
                "component": "core-service",
                "audience": "customers",
                "channel": "email",
                "success_metric": "conversion rate",
                "department": "Operations",
                "sensitivity": "medium",
            }

            description = None
            if random.random() > 0.2:
                desc_prompt = render_prompt(desc_prompt_file, **common_params)
                description = generate_text(
                    desc_prompt,
                    desc_temp,
                    fallback="Complete the task according to project requirements and acceptance criteria.",
                )

            assignee = (
                None
                if random.random() < UNASSIGNED_TASK_PROB
                else random.choice(user_ids)
            )

            tasks.append(
                (
                    task_id,
                    project_id,
                    random.choice(sections_by_project[project_id]),
                    None,
                    task_name,
                    description,
                    assignee,
                    created_at,
                    due_date,
                    None,
                    completed,
                    completed_at,
                )
            )

    conn.executemany(
        "INSERT INTO tasks VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)", tasks
    )
