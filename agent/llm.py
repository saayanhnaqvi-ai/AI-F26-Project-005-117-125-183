"""Optional AI fallback: guess categories for descriptions the keyword rules missed.

Only merchant descriptions are sent. Amounts and dates never leave the computer.
"""
import json
import os
import re
from pathlib import Path

import requests
from dotenv import load_dotenv

from agent.schema import CATEGORIES, UNCLEAR

API_URL = "https://openrouter.ai/api/v1/chat/completions"
TIMEOUT_SECONDS = 30
MAX_DESCRIPTIONS = 50
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


class LLMError(Exception):
    """The AI step could not run. The agent carries on with rules only."""


def get_settings():
    """Return (api_key, model) from the .env file or environment, or raise LLMError."""
    load_dotenv(ENV_PATH)
    key = os.getenv("OPENROUTER_API_KEY", "").strip()
    model = os.getenv("OPENROUTER_MODEL", "").strip()
    if not key or key == "your_key_here" or not model:
        raise LLMError(
            "not set up. Copy .env.example to .env and fill in "
            "OPENROUTER_API_KEY and OPENROUTER_MODEL."
        )
    return key, model


def _parse_mapping(text, descriptions):
    """Turn the model's reply into {description: category}, checking every category."""
    cleaned = re.sub(r"^```(?:json)?\s*|\s*```$", "", text.strip())
    start, end = cleaned.find("{"), cleaned.rfind("}")
    if start == -1 or end <= start:
        raise LLMError("the AI reply was not valid JSON.")
    try:
        data = json.loads(cleaned[start:end + 1])
    except json.JSONDecodeError:
        raise LLMError("the AI reply was not valid JSON.") from None
    if not isinstance(data, dict):
        raise LLMError("the AI reply was not a JSON object.")

    mapping = {}
    for description in descriptions:
        category = str(data.get(description, UNCLEAR)).strip().lower()
        mapping[description] = category if category in CATEGORIES else UNCLEAR
    return mapping


def suggest_categories(descriptions):
    """Ask the model for a category per description. Returns {description: category}."""
    descriptions = list(dict.fromkeys(descriptions))[:MAX_DESCRIPTIONS]
    if not descriptions:
        return {}
    key, model = get_settings()

    allowed = [c for c in CATEGORIES if c != UNCLEAR]
    prompt = (
        f"Allowed categories: {', '.join(allowed)}, {UNCLEAR}.\n"
        f"For each bank transaction description below, choose exactly one category, "
        f"or '{UNCLEAR}' if you cannot tell. Reply with one JSON object only, mapping "
        f"each description (copied exactly) to its category.\n\n"
        f"{json.dumps(descriptions)}"
    )
    try:
        response = requests.post(
            API_URL,
            headers={"Authorization": f"Bearer {key}", "Content-Type": "application/json"},
            json={
                "model": model,
                "temperature": 0,
                "messages": [
                    {"role": "system", "content": "You classify bank transaction descriptions. Reply with JSON only."},
                    {"role": "user", "content": prompt},
                ],
            },
            timeout=TIMEOUT_SECONDS,
        )
    except requests.RequestException as exc:
        raise LLMError(f"could not reach OpenRouter ({exc.__class__.__name__}).") from None

    if response.status_code != 200:
        raise LLMError(f"OpenRouter returned HTTP {response.status_code}: {response.text[:200]}")
    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError):
        raise LLMError("unexpected reply format from OpenRouter.") from None
    return _parse_mapping(content or "", descriptions)