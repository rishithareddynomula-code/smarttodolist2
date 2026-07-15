"""
auth.py — bcrypt-based authentication helpers.
"""

# pyrefly: ignore [missing-import]
import bcrypt
from typing import Optional, Tuple

from utils.database import (
    add_user,
    get_user_by_email,
    get_user_by_id,
    get_user_by_username,
    update_user,
)
from utils.helpers import generate_id, now_iso
from utils.validators import (
    validate_email,
    validate_full_name,
    validate_password,
    validate_username,
    passwords_match,
)


# ---------------------------------------------------------------------------
# Password helpers
# ---------------------------------------------------------------------------

def hash_password(plain: str) -> str:
    """Hash a plain-text password with bcrypt and return the hash string."""
    hashed = bcrypt.hashpw(plain.encode("utf-8"), bcrypt.gensalt())
    return hashed.decode("utf-8")


def check_password(plain: str, hashed: str) -> bool:
    """Verify a plain-text password against a bcrypt hash."""
    try:
        return bcrypt.checkpw(plain.encode("utf-8"), hashed.encode("utf-8"))
    except Exception:
        return False


# ---------------------------------------------------------------------------
# Registration
# ---------------------------------------------------------------------------

def register_user(
    full_name: str,
    username: str,
    email: str,
    password: str,
    confirm_password: str,
) -> Tuple[bool, str, Optional[dict]]:
    """
    Validate inputs and create a new user.

    Returns (success, message, user_dict_or_None).
    """
    # --- Field validation ---
    ok, msg = validate_full_name(full_name)
    if not ok:
        return False, msg, None

    ok, msg = validate_username(username)
    if not ok:
        return False, msg, None

    ok, msg = validate_email(email)
    if not ok:
        return False, msg, None

    ok, msg = validate_password(password)
    if not ok:
        return False, msg, None

    ok, msg = passwords_match(password, confirm_password)
    if not ok:
        return False, msg, None

    # --- Uniqueness checks ---
    if get_user_by_username(username):
        return False, "Username is already taken. Please choose another.", None

    if get_user_by_email(email):
        return False, "An account with this email already exists.", None

    # --- Create user ---
    user = {
        "id": generate_id("USR"),
        "name": full_name.strip(),
        "username": username.strip().lower(),
        "email": email.strip().lower(),
        "password": hash_password(password),
        "created_at": now_iso(),
    }
    add_user(user)
    return True, "Account created successfully! Please log in.", user


# ---------------------------------------------------------------------------
# Login
# ---------------------------------------------------------------------------

def login_user(identifier: str, password: str) -> Tuple[bool, str, Optional[dict]]:
    """
    Authenticate a user by username OR email.

    Returns (success, message, user_dict_or_None).
    """
    identifier = identifier.strip()
    if not identifier or not password:
        return False, "Please enter your credentials.", None

    # Try username first, then email
    user = get_user_by_username(identifier) or get_user_by_email(identifier)
    if not user:
        return False, "No account found with those credentials.", None

    if not check_password(password, user.get("password", "")):
        return False, "Incorrect password. Please try again.", None

    return True, "Welcome back!", user



