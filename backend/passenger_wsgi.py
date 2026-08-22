"""
Passenger entry point for cPanel "Setup Python App".

cPanel/Passenger serves WSGI apps, but FastAPI is ASGI — so we wrap it with
a2wsgi. Passenger imports this file and looks for a module-level `application`.

On shared hosting we default to lite (heuristics-only) mode; override any of
these in the cPanel "Environment variables" UI.
"""

import os
import sys

# Make the app package importable regardless of Passenger's CWD.
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

# Sensible shared-hosting defaults (env vars set in cPanel take precedence).
os.environ.setdefault("ENABLE_ML", "false")
os.environ.setdefault("DEBUG", "false")

from a2wsgi import ASGIMiddleware  # noqa: E402
from app.main import app  # noqa: E402

application = ASGIMiddleware(app)
