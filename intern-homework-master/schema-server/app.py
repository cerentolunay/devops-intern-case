import json
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

app = FastAPI(title="schema-server")

SCHEMA_DIR = Path(os.getenv("SCHEMA_DIR", "/data/schemas"))

def _schema_path(app_name: str) -> Path:
    return SCHEMA_DIR / f"{app_name}.schema.json"

@app.get("/{app_name}")
def get_schema(app_name: str):
    p = _schema_path(app_name)
    if not p.exists():
        raise HTTPException(status_code=404, detail="Schema not found")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read schema: {e}")
