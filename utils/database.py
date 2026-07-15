"""
database.py — JSON file I/O helpers with auto-init and backup.
"""

import json
import os
import shutil
from pathlib import Path
from typing import Any, Optional, List

from utils.helpers import now_iso

# ---------------------------------------------------------------------------
# Paths
# ---------------------------------------------------------------------------
BASE_DIR = Path(__file__).resolve().parent.parent
DB_DIR = BASE_DIR / "database"

USERS_FILE = DB_DIR / "users.json"
TASKS_FILE = DB_DIR / "tasks.json"
HISTORY_FILE = DB_DIR / "history.json"
BACKUP_DIR = DB_DIR / "backups"


# ---------------------------------------------------------------------------
# Initialisation
# ---------------------------------------------------------------------------

def _ensure_dir(path: Path) -> None:
    path.mkdir(parents=True, exist_ok=True)


def _ensure_file(path: Path) -> None:
    """Create a JSON file with an empty list if it doesn't exist."""
    if not path.exists():
        _ensure_dir(path.parent)
        path.write_text("[]", encoding="utf-8")


def init_database() -> None:
    """Create the database directory and all JSON files if they are missing."""
    _ensure_dir(DB_DIR)
    _ensure_dir(BACKUP_DIR)
    for f in (USERS_FILE, TASKS_FILE, HISTORY_FILE):
        _ensure_file(f)


# ---------------------------------------------------------------------------
# Low-level read/write
# ---------------------------------------------------------------------------

def _read(path: Path) -> List[dict]:
    """Read a JSON file and return the parsed list."""
    _ensure_file(path)
    try:
        raw = path.read_text(encoding="utf-8").strip()
        if not raw:
            return []
        return json.loads(raw)
    except (json.JSONDecodeError, OSError):
        return []


def _write(path: Path, data: List[dict]) -> None:
    """Write data to a JSON file atomically."""
    _ensure_dir(path.parent)
    tmp = path.with_suffix(".tmp")
    tmp.write_text(json.dumps(data, indent=2, ensure_ascii=False), encoding="utf-8")
    tmp.replace(path)


# ---------------------------------------------------------------------------
# Backup
# ---------------------------------------------------------------------------

def backup(path: Path) -> None:
    """Create a timestamped backup of a JSON file before a major operation."""
    _ensure_dir(BACKUP_DIR)
    stamp = now_iso().replace(":", "-").replace(".", "-")
    dest = BACKUP_DIR / f"{path.stem}_{stamp}.json"
    shutil.copy2(path, dest)


# ---------------------------------------------------------------------------
# User operations
# ---------------------------------------------------------------------------

def get_all_users() -> List[dict]:
    return _read(USERS_FILE)


def save_users(users: List[dict]) -> None:
    _write(USERS_FILE, users)


def add_user(user: dict) -> None:
    users = get_all_users()
    users.append(user)
    save_users(users)


def get_user_by_username(username: str) -> Optional[dict]:
    username = username.strip().lower()
    for u in get_all_users():
        if u.get("username", "").lower() == username:
            return u
    return None


def get_user_by_email(email: str) -> Optional[dict]:
    email = email.strip().lower()
    for u in get_all_users():
        if u.get("email", "").lower() == email:
            return u
    return None


def get_user_by_id(user_id: str) -> Optional[dict]:
    for u in get_all_users():
        if u.get("id") == user_id:
            return u
    return None


def update_user(user_id: str, updates: dict) -> bool:
    users = get_all_users()
    for i, u in enumerate(users):
        if u.get("id") == user_id:
            users[i].update(updates)
            save_users(users)
            return True
    return False


# ---------------------------------------------------------------------------
# Task operations
# ---------------------------------------------------------------------------

def get_all_tasks() -> List[dict]:
    return _read(TASKS_FILE)


def save_tasks(tasks: List[dict]) -> None:
    _write(TASKS_FILE, tasks)


def get_tasks_by_user(user_id: str) -> List[dict]:
    return [t for t in get_all_tasks() if t.get("user_id") == user_id]


def get_task_by_id(task_id: str) -> Optional[dict]:
    for t in get_all_tasks():
        if t.get("task_id") == task_id:
            return t
    return None


def add_task(task: dict) -> None:
    tasks = get_all_tasks()
    tasks.append(task)
    save_tasks(tasks)


def update_task(task_id: str, updates: dict) -> bool:
    tasks = get_all_tasks()
    for i, t in enumerate(tasks):
        if t.get("task_id") == task_id:
            tasks[i].update(updates)
            save_tasks(tasks)
            return True
    return False


def delete_task_record(task_id: str) -> bool:
    """Permanently remove a task record (used after moving to history)."""
    tasks = get_all_tasks()
    new_tasks = [t for t in tasks if t.get("task_id") != task_id]
    if len(new_tasks) == len(tasks):
        return False
    backup(TASKS_FILE)
    save_tasks(new_tasks)
    return True


# ---------------------------------------------------------------------------
# History operations
# ---------------------------------------------------------------------------

def get_all_history() -> List[dict]:
    return _read(HISTORY_FILE)


def save_history(history: List[dict]) -> None:
    _write(HISTORY_FILE, history)


def get_history_by_user(user_id: str) -> List[dict]:
    return [h for h in get_all_history() if h.get("user_id") == user_id]


def add_history(entry: dict) -> None:
    history = get_all_history()
    history.append(entry)
    save_history(history)


def get_history_entry_by_id(history_id: str) -> Optional[dict]:
    for h in get_all_history():
        if h.get("history_id") == history_id:
            return h
    return None


def delete_history_record(history_id: str) -> bool:
    """Permanently remove a history entry."""
    history = get_all_history()
    new_history = [h for h in history if h.get("history_id") != history_id]
    if len(new_history) == len(history):
        return False
    backup(HISTORY_FILE)
    save_history(new_history)
    return True
