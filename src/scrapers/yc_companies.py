import json
import os
import random

CACHE_PATH = "src/scrapers/cache/yc_companies.json"

DEFAULT_COMPANIES = [
    "Stripe",
    "Airbyte",
    "Segment",
    "Fivetran",
    "Notion",
    "Linear",
    "Datadog",
    "Snowflake",
    "Amplitude",
    "Mixpanel"
]

def load_yc_company_names():
    """
    Loads a cached list of YC-style SaaS company names.
    Used for realistic naming patterns, NOT direct data insertion.
    """
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r") as f:
            return json.load(f)

    # No aggressive scraping – fallback strategy
    sample = random.sample(DEFAULT_COMPANIES, k=len(DEFAULT_COMPANIES))

    os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
    with open(CACHE_PATH, "w") as f:
        json.dump(sample, f)

    return sample
