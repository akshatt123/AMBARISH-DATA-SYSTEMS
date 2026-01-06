import random
from datetime import datetime, timedelta

def random_datetime(start: datetime, end: datetime) -> datetime:
    delta = end - start
    return start + timedelta(seconds=random.randint(0, int(delta.total_seconds())))

def completion_time(created_at: datetime) -> datetime:
    return created_at + timedelta(days=max(1, int(random.lognormvariate(1.5, 0.5))))
