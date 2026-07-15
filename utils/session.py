"""
session.py — Streamlit session state helpers.
"""

import streamlit as st
from typing import Optional


# ---------------------------------------------------------------------------
# Keys
# ---------------------------------------------------------------------------
_USER_KEY = "authenticated_user"
_LOGGED_IN_KEY = "is_logged_in"


# ---------------------------------------------------------------------------
# Auth helpers
# ---------------------------------------------------------------------------

def is_logged_in() -> bool:
    """Return True if a user is authenticated in the current session."""
    return st.session_state.get(_LOGGED_IN_KEY, False)


def get_current_user() -> Optional[dict]:
    """Return the current user dict, or None."""
    return st.session_state.get(_USER_KEY, None)


def login_session(user: dict) -> None:
    """Store the authenticated user in session state."""
    st.session_state[_LOGGED_IN_KEY] = True
    st.session_state[_USER_KEY] = user


def logout_session() -> None:
    """Clear all authentication-related session state."""
    for key in list(st.session_state.keys()):
        del st.session_state[key]



