"""
app.py — Entry point for the Smart Todo Manager Streamlit application.

Handles:
  - Environment variable loading
  - Database initialisation
  - Global CSS injection
  - Authentication gating (login / register forms)
  - Sidebar navigation for authenticated users
"""

import os
import streamlit as st
from pathlib import Path
from dotenv import load_dotenv

# ── Load environment variables ────────────────────────────────────────────
load_dotenv()

# ── Internal imports ──────────────────────────────────────────────────────
from utils.database import init_database
from utils.session import (
    is_logged_in,
    get_current_user,
    login_session,
    logout_session,
)
from utils.auth import register_user, login_user
from utils.helpers import current_date_display, current_time_str

# ── Page config ───────────────────────────────────────────────────────────
st.set_page_config(
    page_title=os.getenv("APP_NAME", "Smart Todo Manager"),
    page_icon="✅",
    layout="wide",
    initial_sidebar_state="expanded",
)

# ── Initialise database ───────────────────────────────────────────────────
init_database()


# ── Inject global CSS ─────────────────────────────────────────────────────
def _inject_css() -> None:
    css_path = Path(__file__).parent / "assets" / "styles.css"
    if css_path.exists():
        css = css_path.read_text(encoding="utf-8")
        st.markdown(f"<style>{css}</style>", unsafe_allow_html=True)

    # Inline overrides for Streamlit internals
    st.markdown(
        """
        <style>
        /* Remove top padding */
        .block-container { padding-top: 1.5rem !important; }
        /* Sidebar logo area */
        .sidebar-logo {
            text-align: center;
            padding: 1.2rem 0 0.6rem;
            font-size: 1.5rem;
            font-weight: 800;
            letter-spacing: 0.04em;
        }
        .sidebar-logo span { color: #6C63FF; }
        </style>
        """,
        unsafe_allow_html=True,
    )


_inject_css()


# ── Auth forms ────────────────────────────────────────────────────────────

def _login_form() -> None:
    st.markdown(
        "<h1 style='text-align:center;font-size:2.2rem;font-weight:800;'>Welcome Back 👋</h1>"
        "<p style='text-align:center;color:#8888AA;margin-bottom:1.8rem;'>Sign in to your account</p>",
        unsafe_allow_html=True,
    )

    with st.form("login_form", clear_on_submit=False):
        identifier = st.text_input("Username or Email", placeholder="you@example.com")
        password = st.text_input("Password", type="password", placeholder="••••••••")
        remember = st.checkbox("Remember me")
        submitted = st.form_submit_button(
            "🔐 Sign In", use_container_width=True, type="primary"
        )

    if submitted:
        if not identifier or not password:
            st.error("Please fill in all fields.")
            return
        with st.spinner("Authenticating…"):
            ok, msg, user = login_user(identifier, password)
        if ok:
            login_session(user)
            st.success(f"✅ {msg}")
            st.rerun()
        else:
            st.error(f"❌ {msg}")


def _register_form() -> None:
    st.markdown(
        "<h1 style='text-align:center;font-size:2.2rem;font-weight:800;'>Create Account ✨</h1>"
        "<p style='text-align:center;color:#8888AA;margin-bottom:1.8rem;'>Join Smart Todo Manager today</p>",
        unsafe_allow_html=True,
    )

    with st.form("register_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            full_name = st.text_input("Full Name", placeholder="Jane Doe")
            email = st.text_input("Email", placeholder="jane@example.com")
            password = st.text_input("Password", type="password", placeholder="••••••••")
        with col2:
            username = st.text_input("Username", placeholder="janedoe")
            st.markdown("<div style='height:28px'></div>", unsafe_allow_html=True)
            confirm = st.text_input(
                "Confirm Password", type="password", placeholder="••••••••"
            )
        submitted = st.form_submit_button(
            "🚀 Create Account", use_container_width=True, type="primary"
        )

    if submitted:
        with st.spinner("Creating your account…"):
            ok, msg, user = register_user(full_name, username, email, password, confirm)
        if ok:
            st.success(f"✅ {msg}")
            st.balloons()
        else:
            st.error(f"❌ {msg}")


# ── Sidebar (authenticated) ───────────────────────────────────────────────

def _sidebar_nav() -> str:
    user = get_current_user()
    with st.sidebar:
        st.markdown(
            "<div class='sidebar-logo'>✅ <span>SmartTodo</span></div>",
            unsafe_allow_html=True,
        )
        st.markdown("---")

        # User greeting
        st.markdown(
            f"<div style='text-align:center;padding:0.5rem 0;'>"
            f"<div style='font-size:2.5rem;'>👤</div>"
            f"<div style='font-weight:700;font-size:1rem;'>{user.get('name','User')}</div>"
            f"<div style='color:#8888AA;font-size:0.8rem;'>@{user.get('username','')}</div>"
            f"</div><hr style='margin:1rem 0;'>",
            unsafe_allow_html=True,
        )

        # Navigation
        pages = {
            "📊 Dashboard": "Dashboard",
            "📁 History": "History",
        }
        if "nav_page" not in st.session_state:
            st.session_state["nav_page"] = "Dashboard"

        for label, page_name in pages.items():
            is_active = st.session_state["nav_page"] == page_name
            btn_style = "primary" if is_active else "secondary"
            if st.button(label, key=f"nav_{page_name}", use_container_width=True, type=btn_style):
                st.session_state["nav_page"] = page_name
                st.rerun()

        st.markdown("---")
        if st.button("🚪 Logout", use_container_width=True, type="secondary"):
            logout_session()
            st.rerun()

        st.markdown(
            f"<div style='text-align:center;color:#8888AA;font-size:0.75rem;padding-top:1rem;'>"
            f"📅 {current_date_display()}<br>🕐 {current_time_str()}"
            f"</div>",
            unsafe_allow_html=True,
        )

    return st.session_state.get("nav_page", "Dashboard")


# ── Main router ───────────────────────────────────────────────────────────

def main() -> None:
    if not is_logged_in():
        # Auth gate
        _, center, _ = st.columns([1, 1.6, 1])
        with center:
            tab_login, tab_register = st.tabs(["🔐 Sign In", "📝 Register"])
            with tab_login:
                _login_form()
            with tab_register:
                _register_form()
        return

    # Authenticated routing
    page = _sidebar_nav()

    if page == "Dashboard":
        from views import Dashboard
        Dashboard.show()
    elif page == "History":
        from views import History
        History.show()


if __name__ == "__main__":
    main()
