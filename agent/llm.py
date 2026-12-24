"""Optional AI fallback: guess categories for descriptions the keyword rules missed.

Two providers: OpenRouter (online) or Ollama (a model running on this computer).
Only merchant descriptions are sent. Amounts and dates never leave the program.
"""
import json
import os
from pyexpat.errors import messages
import re
import time
from pathlib import Path
from unittest import result

import requests
from dotenv import load_dotenv

from agent.schema import CATEGORIES, UNCLEAR

OPENROUTER_URL = "https://openrouter.ai/api/v1/chat/completions"
OLLAMA_DEFAULT_URL = "http://localhost:11434"
TIMEOUT_SECONDS = 30
OLLAMA_TIMEOUT_SECONDS = 180  # a local model is slow, and the first call loads it into memory
MAX_DESCRIPTIONS = 50
MAX_ATTEMPTS = 3
RETRY_WAIT_SECONDS = 4
RETRY_STATUSES = {429, 502, 503}  # busy or temporarily unavailable: worth retrying
ENV_PATH = Path(__file__).resolve().parent.parent / ".env"


class LLMError(Exception):
    """The AI step could not run. The agent carries on with rules only."""


def get_settings():
    """Read the provider settings from .env or the environment, or raise LLMError."""
    load_dotenv(ENV_PATH)
    provider = os.getenv("LLM_PROVIDER", "").strip().lower() or "openrouter"  # blank = default

    if provider == "ollama":
        model = os.getenv("OLLAMA_MODEL", "").strip()
        if not model:
            raise LLMError(
                "not set up. Put OLLAMA_MODEL=<model name> in .env "
                "(the name shown by 'ollama list')."
            )
        url = os.getenv("OLLAMA_URL", "").strip().rstrip("/") or OLLAMA_DEFAULT_URL
        return {"provider": "ollama", "model": model, "url": url}

    if provider == "openrouter":
        key = os.getenv("OPENROUTER_API_KEY", "").strip()
        model = os.getenv("OPENROUTER_MODEL", "").strip()
        if not key or key == "your_key_here" or not model:
            raise LLMError(
                "not set up. Copy .env.example to .env and fill in "
                "OPENROUTER_API_KEY and OPENROUTER_MODEL."
            )
        return {"provider": "openrouter", "model": model, "key": key}

    raise LLMError(f"not set up: unknown LLM_PROVIDER '{provider}'. Use 'openrouter' or 'ollama'.")


def destination_text(settings):
    """Where the merchant names are about to go, in words the user can read."""
    if settings["provider"] == "ollama":
        return "your local Ollama model (nothing leaves this computer)"
    return "OpenRouter (online)"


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


def _ask_openrouter(settings, messages):
    """Send the messages to OpenRouter (retrying when busy) and return the reply text."""
    payload = {"model": settings["model"], "temperature": 0, "messages": messages}
    response = None
    for attempt in range(1, MAX_ATTEMPTS + 1):
        try:
            response = requests.post(
                OPENROUTER_URL,
                headers={"Authorization": f"Bearer {settings['key']}", "Content-Type": "application/json"},
                json=payload,
                timeout=TIMEOUT_SECONDS,
            )
        except requests.RequestException as exc:
            raise LLMError(f"could not reach OpenRouter ({exc.__class__.__name__}).") from None
        if response.status_code not in RETRY_STATUSES or attempt == MAX_ATTEMPTS:
            break
        time.sleep(RETRY_WAIT_SECONDS * attempt)

    if response.status_code != 200:
        raise LLMError(f"OpenRouter returned HTTP {response.status_code}: {response.text[:200]}")
    try:
        return response.json()["choices"][0]["message"]["content"] or ""
    except (ValueError, KeyError, IndexError, TypeError):
        raise LLMError("unexpected reply format from OpenRouter.") from None


def _ask_ollama(settings, messages):
    """Send the messages to the local Ollama server and return the reply text."""
    payload = {
    "model": settings["model"],
    "messages": messages,
    "stream": False,
    "format": "json",
    "think": False,
    "options": {
        "temperature": 0,
        "num_predict": 256
    }
}
    try:
        response = requests.post(
            settings["url"] + "/api/chat", json=payload, timeout=OLLAMA_TIMEOUT_SECONDS
        )
    except requests.ConnectionError:
        raise LLMError(
            f"could not reach Ollama at {settings['url']}. Is it running? "
            "Start the Ollama app, or run 'ollama serve' in another terminal."
        ) from None
    except requests.Timeout:
        raise LLMError(
            f"Ollama took longer than {OLLAMA_TIMEOUT_SECONDS} seconds. "
            "The first request loads the model, so try again."
        ) from None
    except requests.RequestException as exc:
        raise LLMError(f"Ollama request failed ({exc.__class__.__name__}).") from None

    if response.status_code != 200:
        raise LLMError(f"Ollama returned HTTP {response.status_code}: {response.text[:200]}")
    try:
        return response.json()["message"]["content"] or ""
    except (ValueError, KeyError, TypeError):
        raise LLMError("unexpected reply format from Ollama.") from None


def suggest_categories(descriptions):
    """Ask the model for a category per description. Returns {description: category}."""
    descriptions = list(dict.fromkeys(descriptions))[:MAX_DESCRIPTIONS]
    if not descriptions:
        return {}
    settings = get_settings()

    allowed = [c for c in CATEGORIES if c != UNCLEAR]
    prompt = (
        f"Allowed categories: {', '.join(allowed)}, {UNCLEAR}.\n"
        f"For each bank transaction description below, choose exactly one category, "
        f"or '{UNCLEAR}' if you cannot tell. Reply with one JSON object only, mapping "
        f"each description (copied exactly) to its category.\n\n"
        f"{json.dumps(descriptions)}"
    )
    messages = [
        {"role": "system", "content": "You classify bank transaction descriptions. Reply with JSON only."},
        {"role": "user", "content": prompt},
    ]
    if settings["provider"] == "ollama":
        content = _ask_ollama(settings, messages)
    else:
        content = _ask_openrouter(settings, messages)
    return _parse_mapping(content, descriptions)