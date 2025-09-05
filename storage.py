"""
Simple in-memory storage for demo.
FUTURE: Replace with a real DB (SQLite/Postgres/MySQL). You can swap this file
with SQLAlchemy models or a proper repository layer later.
"""

from typing import Dict, List
import time

# --- "Database" ---
USERS: Dict[str, dict] = {}  # key: email, value: user dict
SESSIONS: Dict[str, str] = {}  # token -> email
GUARDIANS: Dict[str, List[dict]] = {}  # email -> list of guardians
SOS_LOGS: Dict[str, List[dict]] = {}  # email -> list of sos events

# Helpers
def now_ts() -> float:
    return time.time()
