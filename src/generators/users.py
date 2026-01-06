import uuid
import random
from faker import Faker

from src.config import ORG_DOMAIN, START_DATE, END_DATE
from src.utils.dates import random_datetime

fake = Faker()

ROLES = ["Engineer", "Product Manager", "Designer", "Marketer", "Operations"]


def generate_users(conn, org_id, n):
    users = []

    for _ in range(n):
        uid = str(uuid.uuid4())
        name = fake.name()
        email = name.lower().replace(" ", ".") + f"@{ORG_DOMAIN}"

        is_active = random.random() > 0.08  # ~8% inactive users

        users.append(
            (
                uid,
                org_id,
                name,
                email,
                fake.random_element(ROLES),
                is_active,
                random_datetime(START_DATE, END_DATE),
            )
        )

    conn.executemany(
        "INSERT INTO users VALUES (?, ?, ?, ?, ?, ?, ?)", users
    )

    return [u[0] for u in users]
