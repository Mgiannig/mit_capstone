"""Vercel entrypoint: exposes the FastAPI app of the ULD planner as ``app``.

The package lives under ``src/``; putting it first on the path makes the deployed
function use the repository copy, next to ``config/``.
"""

import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent / "src"))

from uld_planner.api import app  # noqa: E402,F401
