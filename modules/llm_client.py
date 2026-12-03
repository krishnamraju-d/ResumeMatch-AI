"""
One place to talk to the AI model.

Supports two providers, picked with AI_PROVIDER in .env:

    AI_PROVIDER=ollama   -> local model (free, private, weaker)
    AI_PROVIDER=gemini   -> Google Gemini (needs GEMINI_API_KEY, much better rewrites)

Every call returns parsed JSON (a dict) or None when the model is
unavailable / returned junk. Callers always have a non-AI fallback.
"""

import os
import re
import json

from dotenv import load_dotenv

load_dotenv()


def get_provider():
    return os.getenv("AI_PROVIDER", "ollama").strip().lower()


def get_model():
    if get_provider() == "gemini":
        return os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    return os.getenv("OLLAMA_MODEL", "qwen3:8b")


def describe_provider():
    if get_provider() == "gemini":
        return f"Google Gemini ({get_model()})"
    return f"Local Ollama ({get_model()})"


# Tests can swap in a fake model: set_test_backend(lambda prompt: {...})
_TEST_BACKEND = None


def set_test_backend(func):
    global _TEST_BACKEND
    _TEST_BACKEND = func


def _parse_json(content):

    if not content:
        return None

    content = content.strip()

    # Strip ```json fences and <think> blocks some models add.
    content = re.sub(r"<think>.*?</think>", "", content, flags=re.S)
    content = re.sub(r"^```(?:json)?\s*|\s*```$", "", content.strip())

    try:
        result = json.loads(content)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", content, flags=re.S)
        if not match:
            return None
        try:
            result = json.loads(match.group(0))
        except json.JSONDecodeError:
            return None

    return result if isinstance(result, dict) else None


def _ollama(prompt, max_tokens, temperature):

    from ollama import Client

    client = Client(
        host=os.getenv("OLLAMA_HOST", "http://127.0.0.1:11434"),
        timeout=180
    )

    response = client.chat(
        model=get_model(),
        messages=[{"role": "user", "content": prompt}],
        format="json",
        think=False,
        options={
            "temperature": temperature,
            "num_ctx": 12288,
            "num_predict": max_tokens
        }
    )

    return response.message.content


def _gemini(prompt, max_tokens, temperature):

    from google import genai
    from google.genai import types

    client = genai.Client(api_key=os.getenv("GEMINI_API_KEY"))

    settings = dict(
        response_mime_type="application/json",
        temperature=temperature,
        # Leave room: "thinking" models spend output tokens too.
        max_output_tokens=max(max_tokens * 2, 4096)
    )

    try:
        # Flash models: skip hidden "thinking" for speed and token budget.
        config = types.GenerateContentConfig(
            thinking_config=types.ThinkingConfig(thinking_budget=0),
            **settings
        )
        response = client.models.generate_content(
            model=get_model(), contents=prompt, config=config
        )
    except Exception:
        # Models that require thinking (e.g. Pro) reject budget 0.
        response = client.models.generate_content(
            model=get_model(),
            contents=prompt,
            config=types.GenerateContentConfig(**settings)
        )

    return response.text


def chat_json(prompt, max_tokens=2500, temperature=0.3):
    """Send a prompt, get a dict back (or None on any failure)."""

    try:

        if _TEST_BACKEND is not None:
            result = _TEST_BACKEND(prompt)
            return result if isinstance(result, dict) else None

        if get_provider() == "gemini":
            content = _gemini(prompt, max_tokens, temperature)
        else:
            content = _ollama(prompt, max_tokens, temperature)

        return _parse_json(content)

    except Exception as error:
        print("AI call failed:", error)
        return None


def test_connection():
    result = chat_json('Return {"status": "READY"} as JSON.', max_tokens=20)
    return bool(result)
