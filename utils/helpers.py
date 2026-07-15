"""
helpers.py — Utility functions for ID generation, timestamps, and formatting.
"""

import uuid
from datetime import datetime, timezone
import pytz


# ---------------------------------------------------------------------------
# Constants
# ---------------------------------------------------------------------------
IST = pytz.timezone("Asia/Kolkata")


# ---------------------------------------------------------------------------
# ID generation
# ---------------------------------------------------------------------------

def generate_id(prefix: str = "") -> str:
    """Return a short UUID4-based unique identifier with an optional prefix."""
    unique = str(uuid.uuid4()).replace("-", "")[:12].upper()
    return f"{prefix}{unique}" if prefix else unique


# ---------------------------------------------------------------------------
# Timestamps
# ---------------------------------------------------------------------------

def now_iso() -> str:
    """Return the current UTC datetime as an ISO-8601 string."""
    return datetime.now(timezone.utc).isoformat()


def now_local() -> datetime:
    """Return the current local datetime."""
    return datetime.now()


def format_datetime(iso_str: str, fmt: str = "%d %b %Y, %I:%M %p") -> str:
    """Parse an ISO datetime string and return a human-friendly string."""
    if not iso_str:
        return "—"
    try:
        dt = datetime.fromisoformat(iso_str)
        # Convert UTC → local if aware
        if dt.tzinfo is not None:
            dt = dt.astimezone(IST)
        return dt.strftime(fmt)
    except (ValueError, TypeError):
        return iso_str


def format_date(iso_str: str, fmt: str = "%d %b %Y") -> str:
    """Return a date-only human-friendly string from an ISO datetime string."""
    return format_datetime(iso_str, fmt)


def today_str() -> str:
    """Return today's date as YYYY-MM-DD."""
    return datetime.now().strftime("%Y-%m-%d")


def current_time_str() -> str:
    """Return current time as HH:MM AM/PM."""
    return datetime.now().strftime("%I:%M %p")


def current_date_display() -> str:
    """Return today's date as 'Tuesday, 15 July 2026'."""
    return datetime.now().strftime("%A, %d %B %Y")


# ---------------------------------------------------------------------------
# Priority helpers
# ---------------------------------------------------------------------------

PRIORITY_ORDER = {"High": 0, "Medium": 1, "Low": 2}
PRIORITY_EMOJI = {"High": "🔴", "Medium": "🟡", "Low": "🟢"}
PRIORITY_COLOR = {
    "High": "#FF4757",
    "Medium": "#FFA502",
    "Low": "#2ED573",
}
STATUS_EMOJI = {
    "Pending": "⏳",
    "Completed": "✅",
    "Deleted": "🗑️",
}


def priority_badge(priority: str) -> str:
    """Return an HTML badge for a priority level."""
    color = PRIORITY_COLOR.get(priority, "#888")
    emoji = PRIORITY_EMOJI.get(priority, "")
    return (
        f'<span style="background:{color};color:#fff;padding:2px 10px;'
        f'border-radius:12px;font-size:0.78rem;font-weight:600;">'
        f"{emoji} {priority}</span>"
    )


def status_badge(status: str) -> str:
    """Return an HTML badge for a status."""
    color_map = {
        "Pending": "#FFA502",
        "Completed": "#2ED573",
        "Deleted": "#FF4757",
    }
    color = color_map.get(status, "#888")
    emoji = STATUS_EMOJI.get(status, "")
    return (
        f'<span style="background:{color};color:#fff;padding:2px 10px;'
        f'border-radius:12px;font-size:0.78rem;font-weight:600;">'
        f"{emoji} {status}</span>"
    )


# ---------------------------------------------------------------------------
# Misc
# ---------------------------------------------------------------------------

def truncate(text: str, max_len: int = 60) -> str:
    """Truncate a string to max_len characters."""
    if not text:
        return ""
    return text if len(text) <= max_len else text[: max_len - 3] + "..."
