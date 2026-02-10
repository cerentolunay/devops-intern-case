import json
import os
from pathlib import Path
from fastapi import FastAPI, HTTPException
from fastapi.responses import JSONResponse

app = FastAPI(title="values-server")

VALUES_DIR = Path(os.getenv("VALUES_DIR", "/data/values"))

def _values_path(app_name: str) -> Path:
    # expects files like: chat.value.json
    return VALUES_DIR / f"{app_name}.value.json"

@app.get("/{app_name}")
def get_values(app_name: str):
    p = _values_path(app_name)
    if not p.exists():
        raise HTTPException(status_code=404, detail="Values not found")
    try:
        data = json.loads(p.read_text(encoding="utf-8"))
        return JSONResponse(content=data)
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Failed to read values: {e}")
