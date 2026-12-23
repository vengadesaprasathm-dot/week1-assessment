from typing import Any
from .config import API_KEY, MODEL

def get_client():
    if not API_KEY:
        return None
    try:
        from openai import OpenAI
        return OpenAI(api_key=API_KEY)
    except Exception:
        return None

def chat_json(system: str, user: str, temperature: float = 0.0) -> dict[str, Any] | None:
    client = get_client()
    if client is None:
        return None
    try:
        response = client.chat.completions.create(
            model=MODEL,
            temperature=temperature,
            response_format={"type": "json_object"},
            messages=[{"role":"system","content":system},{"role":"user","content":user}],
        )
        import json
        return json.loads(response.choices[0].message.content or "{}")
    except Exception:
        return None

def chat_text(system: str, user: str, temperature: float = 0.0) -> str | None:
    client = get_client()
    if client is None:
        return None
    try:
        response = client.chat.completions.create(
            model=MODEL, temperature=temperature,
            messages=[{"role":"system","content":system},{"role":"user","content":user}],
        )
        return response.choices[0].message.content or ""
    except Exception:
        return None
