import json
import os
import re
from typing import Any, Dict, Optional

import httpx
from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from jsonschema import validate
from jsonschema.exceptions import ValidationError

app = FastAPI(title="bot-server")

SCHEMA_URL = os.getenv("SCHEMA_URL", "http://schema-server:5001")
VALUES_URL = os.getenv("VALUES_URL", "http://values-server:5002")
OLLAMA_URL = os.getenv("OLLAMA_URL", "http://ollama:11434")
OLLAMA_MODEL = os.getenv("OLLAMA_MODEL", "llama3.1:8b")

ALLOWED_APPS = {"chat", "matchmaking", "tournament"}

class MessageIn(BaseModel):
    input: str

def _extract_json_object(text: str) -> Dict[str, Any]:
    """
    Ollama sometimes returns extra text.
    Try to extract the first {...} JSON object safely.
    """
    # quick path
    text = text.strip()
    if text.startswith("{") and text.endswith("}"):
        return json.loads(text)

    # find first JSON object by scanning braces
    start = text.find("{")
    if start == -1:
        raise ValueError("No JSON object found in model output")

    depth = 0
    for i in range(start, len(text)):
        if text[i] == "{":
            depth += 1
        elif text[i] == "}":
            depth -= 1
            if depth == 0:
                candidate = text[start : i + 1]
                return json.loads(candidate)

    raise ValueError("Unclosed JSON object in model output")

async def _ollama_generate(prompt: str) -> str:
    payload = {
        "model": OLLAMA_MODEL,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.0,
        },
    }
    async with httpx.AsyncClient(timeout=60) as client:
        r = await client.post(f"{OLLAMA_URL}/api/generate", json=payload)
        r.raise_for_status()
        data = r.json()
        # /api/generate returns: {"response": "...", ...}
        return (data.get("response") or "").strip()

def pick_app_jk(user_input: str) -> Optional[str]:
    """
    Simple fallback heuristic (no LLM) if needed.
    Keep it conservative.
    """
    s = user_input.lower()
    for a in ALLOWED_APPS:
        if a in s:
            return a
    # service name hints
    if "tournament" in s:
        return "tournament"
    if "matchmaking" in s:
        return "matchmaking"
    if "chat" in s:
        return "chat"
    return None

async def _llm_pick_app(user_input: str) -> str:
    prompt = f"""
You are a classifier.
Return ONLY one token from this set: chat, matchmaking, tournament
If you are unsure, choose the closest match.

User input:
{user_input}
""".strip()

    out = await _ollama_generate(prompt)
    # normalize
    out = out.strip().lower()
    out = re.sub(r"[^a-z]", "", out)  # keep letters only
    if out in ALLOWED_APPS:
        return out

    # fallback heuristic
    fb = pick_app_jk(user_input)
    if fb:
        return fb

    raise HTTPException(status_code=404, detail="Could not determine application")

async def _fetch_json(url: str) -> Dict[str, Any]:
    async with httpx.AsyncClient(timeout=20) as client:
        r = await client.get(url)
        if r.status_code == 404:
            raise HTTPException(status_code=404, detail=f"Not found: {url}")
        r.raise_for_status()
        return r.json()

async def _llm_update_values(user_input: str, schema: Dict[str, Any], values: Dict[str, Any]) -> Dict[str, Any]:
    prompt = f"""
You are a JSON editor.

Rules:
- Return ONLY a single JSON object (no markdown, no explanations).
- The output must strictly follow the provided JSON Schema.
- Preserve all unrelated fields exactly.
- Apply ONLY the change requested by the user.

User request:
{user_input}

JSON Schema:
{json.dumps(schema, ensure_ascii=False)}

Current Values JSON:
{json.dumps(values, ensure_ascii=False)}

Return the updated Values JSON ONLY:
""".strip()

    out = await _ollama_generate(prompt)
    try:
        new_values = _extract_json_object(out)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Model returned non-JSON output: {e}")

    # validate against schema
    try:
        validate(instance=new_values, schema=schema)
    except ValidationError as ve:
        # this is an expected class of failure; surface it clearly
        raise HTTPException(status_code=422, detail=f"Schema validation failed: {ve.message}")

    return new_values

@app.post("/message")
async def message(body: MessageIn):
    user_input = body.input.strip()
    if not user_input:
        raise HTTPException(status_code=400, detail="input is required")

    app_name = await _llm_pick_app(user_input)

    schema = await _fetch_json(f"{SCHEMA_URL}/{app_name}")
    values = await _fetch_json(f"{VALUES_URL}/{app_name}")

    new_values = await _llm_update_values(user_input, schema, values)
    return new_values
