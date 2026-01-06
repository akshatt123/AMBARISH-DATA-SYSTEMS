def validate_task(task):
    assert task["completed_at"] is None or task["completed"]
