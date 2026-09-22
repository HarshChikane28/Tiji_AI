"""Vercel entrypoint for the FastAPI application.

Deploy the backend as a separate Vercel project with `backend` as its root
directory. Long-running scraping still requires a worker host such as Railway
or Render because Vercel Functions are request-based.
"""
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))

from app.main import app

__all__ = ["app"]
