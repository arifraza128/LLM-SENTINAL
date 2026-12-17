"""Vercel Serverless Function entrypoint for LLM Sentinel FastAPI backend."""

from pathlib import Path
import sys

_REPO_ROOT = Path(__file__).resolve().parent.parent
_BACKEND_DIR = _REPO_ROOT / "backend"

for _p in (str(_REPO_ROOT), str(_BACKEND_DIR)):
    if _p not in sys.path:
        sys.path.insert(0, _p)

from app.database.session import init_db  # noqa: E402
from app.main import app  # noqa: E402

# Ensure SQLite tables exist on serverless cold start even if ASGI lifespan is bypassed
init_db()
