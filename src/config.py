from datetime import datetime, timedelta

ORG_NAME = "Ambarish Data Systems, Inc."
ORG_DOMAIN = "ambarishdatasystems.com"

RUN_ID = datetime.now().strftime("%Y%m%d_%H%M%S")
DB_PATH = f"output/asana_simulation_{RUN_ID}.sqlite"

# Scale (safe defaults; configurable)
NUM_USERS = 50
NUM_TEAMS = 6
PROJECTS_PER_TEAM = (2, 5)
TASKS_PER_PROJECT = (8, 20)

START_DATE = datetime.now() - timedelta(days=365)
END_DATE = datetime.now()

UNASSIGNED_TASK_PROB = 0.15
SUBTASK_PROB = 0.2
ARCHIVED_PROJECT_PROB = 0.2
