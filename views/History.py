"""
History.py — Deleted task history page with restore, permanent delete, search & filter.
"""

import streamlit as st

from utils.database import (
    get_history_by_user,
    delete_history_record,
    add_task,
    save_history,
    get_all_history,
)
from utils.session import get_current_user
from utils.helpers import (
    generate_id,
    now_iso,
    format_datetime,
    format_date,
    priority_badge,
    status_badge,
    truncate,
)

PRIORITIES = ["High", "Medium", "Low"]
CATEGORIES = [
    "Work", "Personal", "Study", "Health", "Finance",
    "Shopping", "Travel", "Other",
]


# ── Restore a history entry ───────────────────────────────────────────────

def _restore_task(entry: dict, user_id: str) -> None:
    """Move a history entry back into tasks.json."""
    task = {
        "task_id": entry.get("task_id") or generate_id("TSK"),
        "user_id": user_id,
        "title": entry.get("title", ""),
        "description": entry.get("description", ""),
        "priority": entry.get("priority", "Medium"),
        "category": entry.get("category", "Other"),
        "status": "Pending",
        "created_at": entry.get("created_at", now_iso()),
        "due_date": entry.get("due_date", ""),
        "restored_at": now_iso(),
    }
    add_task(task)
    delete_history_record(entry["history_id"])


# ── Render ────────────────────────────────────────────────────────────────

def show() -> None:
    user = get_current_user()
    if not user:
        st.error("Please log in.")
        return

    user_id = user["id"]

    st.markdown(
        "<h1 style='font-size:1.8rem;font-weight:800;'>🗂️ Task History</h1>"
        "<p style='color:#8888AA;'>Deleted tasks are safely stored here. Restore or permanently remove them.</p>",
        unsafe_allow_html=True,
    )

    history = get_history_by_user(user_id)

    if not history:
        st.markdown(
            "<div style='text-align:center;padding:4rem;color:#8888AA;'>"
            "<div style='font-size:4rem;'>📭</div>"
            "<h3>No history yet</h3>"
            "<p>Tasks you delete from the Dashboard will appear here.</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        return

    # ── Search & Filter ───────────────────────────────────────────────────
    st.markdown("<div class='section-title'>🔍 Search & Filter</div>", unsafe_allow_html=True)
    f1, f2, f3, f4, f5 = st.columns([3, 1, 1, 1, 1])
    with f1:
        search = st.text_input("Search", placeholder="Search by title…", label_visibility="collapsed")
    with f2:
        filter_prio = st.selectbox("Priority", ["All"] + PRIORITIES, label_visibility="collapsed")
    with f3:
        filter_cat = st.selectbox("Category", ["All"] + CATEGORIES, label_visibility="collapsed")
    with f4:
        filter_status = st.selectbox("Status", ["All", "Pending", "Completed"], label_visibility="collapsed")
    with f5:
        sort_by = st.selectbox("Sort", ["Newest", "Oldest", "Alphabetical"], label_visibility="collapsed")

    # Apply filters
    filtered = history
    if search:
        sl = search.lower()
        filtered = [h for h in filtered if sl in h.get("title", "").lower() or sl in h.get("description", "").lower()]
    if filter_prio != "All":
        filtered = [h for h in filtered if h.get("priority") == filter_prio]
    if filter_cat != "All":
        filtered = [h for h in filtered if h.get("category") == filter_cat]
    if filter_status != "All":
        filtered = [h for h in filtered if h.get("status") == filter_status]

    # Sort
    if sort_by == "Newest":
        filtered = sorted(filtered, key=lambda h: h.get("deleted_at", ""), reverse=True)
    elif sort_by == "Oldest":
        filtered = sorted(filtered, key=lambda h: h.get("deleted_at", ""))
    elif sort_by == "Alphabetical":
        filtered = sorted(filtered, key=lambda h: h.get("title", "").lower())

    st.markdown(
        f"<p style='color:#8888AA;font-size:0.85rem;'>Showing {len(filtered)} of {len(history)} entries</p>",
        unsafe_allow_html=True,
    )

    if not filtered:
        st.info("No history entries match your filters.")
        return

    # ── Table ─────────────────────────────────────────────────────────────
    st.markdown("<div class='section-title'>🗂️ History Entries</div>", unsafe_allow_html=True)

    for entry in filtered:
        hid = entry["history_id"]
        title = truncate(entry.get("title", "Untitled"), 50)
        desc = truncate(entry.get("description", ""), 60)
        deleted_at = format_datetime(entry.get("deleted_at", ""))
        created_at = format_date(entry.get("created_at", ""))

        with st.container():
            cols = st.columns([2.5, 1.5, 1, 1, 1.5, 1.5, 1.5])
            cols[0].markdown(
                f"**{title}**\n\n<small style='color:#8888AA;'>{desc}</small>",
                unsafe_allow_html=True,
            )
            cols[1].markdown(f"🏷️ {entry.get('category','')}")
            cols[2].markdown(priority_badge(entry.get("priority", "Medium")), unsafe_allow_html=True)
            cols[3].markdown(status_badge(entry.get("status", "Pending")), unsafe_allow_html=True)
            cols[4].markdown(f"<small>🗑️ {deleted_at}</small>", unsafe_allow_html=True)
            cols[5].markdown(f"<small>📅 {created_at}</small>", unsafe_allow_html=True)

            with cols[6]:
                r1, r2 = st.columns(2)
                with r1:
                    if st.button("♻️", key=f"restore_{hid}", help="Restore task"):
                        _restore_task(entry, user_id)
                        st.success(f"✅ '{entry.get('title','')}' restored to Dashboard!")
                        st.rerun()
                with r2:
                    if st.button("❌", key=f"perm_del_{hid}", help="Permanently delete"):
                        st.session_state[f"confirm_del_{hid}"] = True
                        st.rerun()

        # Confirmation dialog
        if st.session_state.get(f"confirm_del_{hid}", False):
            st.warning(
                f"⚠️ Are you sure you want to **permanently delete** *'{entry.get('title','')}'*? This cannot be undone."
            )
            c1, c2, _ = st.columns([1, 1, 4])
            with c1:
                if st.button("🗑️ Yes, Delete", key=f"confirm_yes_{hid}", type="primary"):
                    delete_history_record(hid)
                    del st.session_state[f"confirm_del_{hid}"]
                    st.success("🗑️ Permanently deleted.")
                    st.rerun()
            with c2:
                if st.button("Cancel", key=f"confirm_no_{hid}"):
                    del st.session_state[f"confirm_del_{hid}"]
                    st.rerun()

        st.markdown("<hr style='margin:4px 0;opacity:0.1;'>", unsafe_allow_html=True)
