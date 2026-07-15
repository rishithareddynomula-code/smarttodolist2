"""
validators.py — Form validation functions.
"""

import re
from typing import Tuple


# ---------------------------------------------------------------------------
# Email
# ---------------------------------------------------------------------------

EMAIL_REGEX = re.compile(r"^[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+$")


def validate_email(email: str) -> Tuple[bool, str]:
    """Validate an email address format."""
    email = email.strip()
    if not email:
        return False, "Email cannot be empty."
    if not EMAIL_REGEX.match(email):
        return False, "Please enter a valid email address."
    return True, ""


# ---------------------------------------------------------------------------
# Password
# ---------------------------------------------------------------------------

def validate_password(password: str) -> Tuple[bool, str]:
    """
    Validate password strength:
    - Minimum 8 characters
    - At least one uppercase letter
    - At least one lowercase letter
    - At least one digit
    - At least one special character
    """
    if len(password) < 8:
        return False, "Password must be at least 8 characters."
    if not re.search(r"[A-Z]", password):
        return False, "Password must contain at least one uppercase letter."
    if not re.search(r"[a-z]", password):
        return False, "Password must contain at least one lowercase letter."
    if not re.search(r"\d", password):
        return False, "Password must contain at least one number."
    if not re.search(r"[!@#$%^&*(),.?\":{}|<>_\-+=/\\[\];'`~]", password):
        return False, "Password must contain at least one special character."
    return True, ""


def passwords_match(password: str, confirm: str) -> Tuple[bool, str]:
    """Check that two passwords are identical."""
    if password != confirm:
        return False, "Passwords do not match."
    return True, ""


# ---------------------------------------------------------------------------
# Username
# ---------------------------------------------------------------------------

USERNAME_REGEX = re.compile(r"^[a-zA-Z0-9_]{3,30}$")


def validate_username(username: str) -> Tuple[bool, str]:
    """
    Validate username:
    - 3–30 characters
    - Letters, numbers, underscores only
    """
    username = username.strip()
    if not username:
        return False, "Username cannot be empty."
    if not USERNAME_REGEX.match(username):
        return False, (
            "Username must be 3–30 characters and contain only "
            "letters, numbers, or underscores."
        )
    return True, ""


# ---------------------------------------------------------------------------
# Full name
# ---------------------------------------------------------------------------

def validate_full_name(name: str) -> Tuple[bool, str]:
    """Validate that a full name is not empty and reasonable."""
    name = name.strip()
    if not name:
        return False, "Full name cannot be empty."
    if len(name) < 2:
        return False, "Full name is too short."
    if len(name) > 100:
        return False, "Full name is too long."
    return True, ""


# ---------------------------------------------------------------------------
# Task title
# ---------------------------------------------------------------------------

def validate_task_title(title: str) -> Tuple[bool, str]:
    """Validate that a task title is not blank."""
    title = title.strip()
    if not title:
        return False, "Task title cannot be empty."
    if len(title) > 200:
        return False, "Task title is too long (max 200 characters)."
    return True, ""
