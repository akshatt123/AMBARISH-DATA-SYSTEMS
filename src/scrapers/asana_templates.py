import requests
from bs4 import BeautifulSoup
import json
import os

CACHE_PATH = "src/scrapers/cache/asana_templates.json"

DEFAULT_PROJECT_NAMES = [
    "Product Launch Plan",
    "Sprint Planning",
    "Bug Triage",
    "Marketing Campaign",
    "Customer Onboarding",
    "Infrastructure Migration"
]

def fetch_asana_templates():
    """
    Fetches public Asana template titles to derive realistic
    project naming patterns.

    This is best-effort and non-blocking.
    """
    if os.path.exists(CACHE_PATH):
        with open(CACHE_PATH, "r") as f:
            return json.load(f)

    try:
        url = "https://asana.com/templates"
        response = requests.get(url, timeout=5)
        response.raise_for_status()

        soup = BeautifulSoup(response.text, "html.parser")
        titles = []

        for h in soup.find_all(["h2", "h3"]):
            text = h.get_text(strip=True)
            if 5 < len(text) < 60:
                titles.append(text)

        titles = list(set(titles))[:50]

        os.makedirs(os.path.dirname(CACHE_PATH), exist_ok=True)
        with open(CACHE_PATH, "w") as f:
            json.dump(titles, f)

        return titles or DEFAULT_PROJECT_NAMES

    except Exception:
        return DEFAULT_PROJECT_NAMES
