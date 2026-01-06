import os
from collections import defaultdict
from pathlib import Path
import google.generativeai as genai
import time
from google.api_core.exceptions import ResourceExhausted
from dotenv import load_dotenv

load_dotenv()

genai.configure(api_key=os.getenv("GEMINI_API_KEY"))
MODEL = genai.GenerativeModel("gemini-3-flash-preview")

PROMPT_DIR = Path("prompts")


def load_prompt(prompt_name: str) -> str:
    """
    Loads a prompt template from the prompts directory.
    """
    prompt_path = PROMPT_DIR / prompt_name
    if not prompt_path.exists():
        raise FileNotFoundError(f"Prompt not found: {prompt_path}")
    return prompt_path.read_text(encoding="utf-8")


def render_prompt(prompt_name: str, **kwargs) -> str:
    """
    Loads a prompt template and fills in parameters.
    """
    template = load_prompt(prompt_name)
    safe_kwargs = defaultdict(str, kwargs)
    return template.format_map(safe_kwargs)


def generate_text(prompt: str, temperature: float, fallback: str = None) -> str:
    try:
        response = MODEL.generate_content(
            prompt,
            generation_config={
                "temperature": temperature,
                "max_output_tokens": 256
            }
        )
        return response.text.strip()

    except ResourceExhausted:
        # Graceful degradation for free-tier quota limits
        time.sleep(2)  # small backoff

        if fallback:
            return fallback

        # Final safe fallback
        return "Follow up on task requirements and next steps."
