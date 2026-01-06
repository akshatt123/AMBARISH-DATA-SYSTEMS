
# Asana Workspace Simulation – Seed Data Generator

**Ambarish Data Systems**

## Overview

This project generates a **realistic, high-quality seed dataset** simulating how a large B2B SaaS company uses **Asana** for project management.
The dataset is designed to seed a **reinforcement learning (RL) environment** for evaluating and training computer-use AI agents on enterprise workflows.

The system programmatically creates an Asana-like workspace with:

* Users, teams, and team memberships
* Projects, sections, and tasks (with subtasks support)
* Comments, custom fields, tags, and task-tag relationships
* Realistic temporal, relational, and behavioral patterns

All data is generated automatically and stored in a **SQLite database**, ensuring reproducibility and portability.

---

## Key Goals

* **Data realism**: Avoid synthetic shortcuts (e.g., “Task 1”, uniform dates)
* **Enterprise scale modeling**: Reflect real SaaS org workflows
* **Temporal & relational consistency**: No impossible timestamps or broken links
* **LLM-augmented content**: Realistic task names, descriptions, and comments
* **Robustness**: Graceful handling of LLM rate limits and API constraints

---

## Project Structure

```
.
├── README.md
├── requirements.txt
├── schema.sql
├── .env.example
├── src/
│   ├── main.py                  # Orchestrates full data generation
│   ├── config.py                # Scale, time range, feature flags
│   ├── generators/
│   │   ├── users.py
│   │   ├── teams.py
│   │   ├── projects.py
│   │   ├── sections.py
│   │   ├── tasks.py
│   │   ├── comments.py
│   │   ├── custom_fields.py
│   │   └── tags_attachments.py
│   ├── utils/
│   │   ├── dates.py             # Temporal distributions & helpers
│   │   ├── llm_client.py        # Gemini wrapper + fallback logic
│   │   ├── sampling.py
│   │   └── validation.py
│   └── scrapers/
│       ├── asana_templates.py   # Cached Asana template patterns
│       └── yc_companies.py      # YC company name source
├── prompts/                     # LLM prompt templates
└── output/
    └── asana_simulation_<RUN_ID>.sqlite
```

---

## Data Model (High Level)

The schema models core Asana entities:

* **organizations**
* **users**
* **teams**
* **team_memberships**
* **projects**
* **sections**
* **tasks**
* **comments**
* **custom_field_definitions**
* **custom_field_values**
* **tags**
* **task_tags**

The schema is **relational and engine-agnostic**, implemented in SQLite for portability.

---

## Data Realism Highlights

### Tasks

* Varying completion rates by project type
* Unassigned tasks (~10–15%)
* Overdue tasks (~5%)
* Incomplete, completed, and in-progress work
* Non-uniform task counts per project

### Temporal Consistency

* `completed_at ≥ created_at`
* `comment.created_at ≥ task.created_at`
* Overdue tasks are always incomplete

### Organizational Behavior

* Users distributed across teams
* Teams with realistic sizes (5–8 members)
* Users may belong to multiple teams
* Inactive users (~5–10%)

### LLM Usage

* LLM-generated task names, descriptions, and comments
* Prompt templates vary by project type
* Graceful fallback to deterministic text if API quota is exceeded

---

## Configuration

All scale and behavior controls live in `src/config.py`.

Example (debug / fast mode):

```python
NUM_USERS = 50
NUM_TEAMS = 6
PROJECTS_PER_TEAM = (2, 5)
TASKS_PER_PROJECT = (8, 20)
UNASSIGNED_TASK_PROB = 0.15
```

The same pipeline can scale up to thousands of users by changing config values.

---

## Setup Instructions

### 1. Create virtual environment (using `uv`)

```bash
uv init
uv venv
.venv\Scripts\activate   # Windows
```

### 2. Install dependencies

```bash
uv pip install -r requirements.txt
```

### 3. Set environment variables

Create `.env` from `.env.example`:

```env
GEMINI_API_KEY=your_api_key_here
```

---

## Running the Generator

From the **project root**:

```bash
set PYTHONPATH=.
python src/main.py
```

Each run generates a **new versioned SQLite database**:

```
output/asana_simulation_YYYYMMDD_HHMMSS.sqlite
```

No manual database edits are required.

---

## Validation & Sanity Checks

Example validation queries:

```sql
-- Overdue tasks
SELECT COUNT(*) 
FROM tasks 
WHERE completed = 0 AND due_date < DATE('now');

-- Team sizes
SELECT t.name, COUNT(tm.user_id)
FROM teams t
JOIN team_memberships tm ON t.team_id = tm.team_id
GROUP BY t.team_id;

-- Tasks with comments
SELECT COUNT(DISTINCT task_id) FROM comments;

-- Tags applied
SELECT COUNT(DISTINCT task_id) FROM task_tags;
```

These checks confirm realism, consistency, and coverage.

---

## Design Decisions

### Why SQLite?

* Portable, file-based, deterministic
* Ideal for dataset generation & review
* Schema is easily portable to MySQL/Postgres

### Why LLM + fallback?

* LLMs provide realism
* Free-tier APIs have rate limits
* Fallback ensures pipeline robustness and reproducibility

### Why not manual data entry?

* Breaks reproducibility
* Undermines evaluation rigor
* All data is generated programmatically


