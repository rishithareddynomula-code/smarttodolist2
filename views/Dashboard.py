from typing import List
"""
Dashboard.py — Task management dashboard page.
"""

import streamlit as st
import plotly.express as px
import plotly.graph_objects as go
import pandas as pd
from datetime import datetime, date

from utils.database import (
    get_tasks_by_user,
    add_task,
    update_task,
    delete_task_record,
    add_history,
)
from utils.session import get_current_user
from utils.helpers import (
    generate_id,
    now_iso,
    format_date,
    format_datetime,
    current_date_display,
    current_time_str,
    priority_badge,
    status_badge,
    PRIORITY_COLOR,
    today_str,
    truncate,
)
from utils.validators import validate_task_title

# ── Constants ─────────────────────────────────────────────────────────────
PRIORITIES = ["High", "Medium", "Low"]
CATEGORIES = [
    "Work", "Personal", "Study", "Health", "Finance",
    "Shopping", "Travel", "Other",
]
STATUSES = ["Pending", "Completed"]


# ── Helpers ───────────────────────────────────────────────────────────────

def _active_tasks(user_id: str) -> List[dict]:
    """Return non-deleted tasks for the user, newest first."""
    tasks = get_tasks_by_user(user_id)
    active = [t for t in tasks if t.get("status") != "Deleted"]
    return sorted(active, key=lambda t: t.get("created_at", ""), reverse=True)


def _move_to_history(task: dict, user_id: str) -> None:
    """Move a task to history.json and remove it from tasks.json."""
    entry = {
        "history_id": generate_id("HIS"),
        "task_id": task["task_id"],
        "user_id": user_id,
        "title": task.get("title", ""),
        "description": task.get("description", ""),
        "priority": task.get("priority", ""),
        "category": task.get("category", ""),
        "status": task.get("status", "Pending"),
        "created_at": task.get("created_at", ""),
        "due_date": task.get("due_date", ""),
        "deleted_at": now_iso(),
    }
    add_history(entry)
    delete_task_record(task["task_id"])


# ── Stats ─────────────────────────────────────────────────────────────────

def _render_stats(tasks: List[dict], deleted_count: int) -> None:
    total = len(tasks)
    pending = sum(1 for t in tasks if t.get("status") == "Pending")
    completed = sum(1 for t in tasks if t.get("status") == "Completed")

    cols = st.columns(4)
    stat_data = [
        ("📋", str(total), "Total Tasks", "#6C63FF"),
        ("⏳", str(pending), "Pending", "#FFA502"),
        ("✅", str(completed), "Completed", "#2ED573"),
        ("🗑️", str(deleted_count), "In History", "#FF4757"),
    ]
    for col, (icon, val, label, color) in zip(cols, stat_data):
        with col:
            st.markdown(
                f"""
                <div class="stat-card animate-in" style="border-top:3px solid {color};">
                  <div class="stat-icon">{icon}</div>
                  <div class="stat-value" style="color:{color};">{val}</div>
                  <div class="stat-label">{label}</div>
                </div>
                """,
                unsafe_allow_html=True,
            )


# ── Charts ────────────────────────────────────────────────────────────────

def _render_charts(tasks: List[dict]) -> None:
    if not tasks:
        return

    st.markdown("<div class='section-title'>📈 Analytics</div>", unsafe_allow_html=True)
    col1, col2 = st.columns(2)

    # Donut — status breakdown
    with col1:
        status_counts = {"Pending": 0, "Completed": 0}
        for t in tasks:
            s = t.get("status", "Pending")
            status_counts[s] = status_counts.get(s, 0) + 1
        fig = go.Figure(
            data=[
                go.Pie(
                    labels=list(status_counts.keys()),
                    values=list(status_counts.values()),
                    hole=0.55,
                    marker_colors=["#FFA502", "#2ED573"],
                )
            ]
        )
        fig.update_layout(
            title="Task Status",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#E8E8F0",
            showlegend=True,
            margin=dict(t=40, b=10, l=10, r=10),
            height=280,
        )
        st.plotly_chart(fig, use_container_width=True)

    # Bar — priority breakdown
    with col2:
        prio_counts = {"High": 0, "Medium": 0, "Low": 0}
        for t in tasks:
            p = t.get("priority", "Medium")
            prio_counts[p] = prio_counts.get(p, 0) + 1
        fig2 = go.Figure(
            data=[
                go.Bar(
                    x=list(prio_counts.keys()),
                    y=list(prio_counts.values()),
                    marker_color=[PRIORITY_COLOR[k] for k in prio_counts],
                    text=list(prio_counts.values()),
                    textposition="outside",
                )
            ]
        )
        fig2.update_layout(
            title="Tasks by Priority",
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor="rgba(0,0,0,0)",
            font_color="#E8E8F0",
            showlegend=False,
            margin=dict(t=40, b=10, l=10, r=10),
            height=280,
            yaxis=dict(gridcolor="rgba(255,255,255,0.06)"),
        )
        st.plotly_chart(fig2, use_container_width=True)

    # Productivity progress bar
    total = len(tasks)
    completed = sum(1 for t in tasks if t.get("status") == "Completed")
    pct = completed / total if total else 0
    st.markdown(
        f"<div class='section-title'>🏆 Productivity — {completed}/{total} tasks completed</div>",
        unsafe_allow_html=True,
    )
    st.progress(pct)


# ── Add Task Form ─────────────────────────────────────────────────────────

def _render_add_form(user_id: str) -> None:
    st.markdown("<div class='section-title'>➕ Add New Task</div>", unsafe_allow_html=True)

    with st.form("add_task_form", clear_on_submit=True):
        col1, col2 = st.columns(2)
        with col1:
            title = st.text_input("Task Title *", placeholder="e.g. Finish quarterly report")
            description = st.text_area("Description", placeholder="Optional details…", height=90)
            priority = st.selectbox("Priority", PRIORITIES, index=1)
        with col2:
            category = st.selectbox("Category", CATEGORIES)
            due_date = st.date_input("Due Date", value=date.today(), min_value=date.today())

        c1, c2 = st.columns([1, 3])
        with c1:
            submitted = st.form_submit_button("➕ Add Task", type="primary", use_container_width=True)
        with c2:
            st.form_submit_button("🔄 Reset", use_container_width=True)

    if submitted:
        ok, msg = validate_task_title(title)
        if not ok:
            st.error(f"❌ {msg}")
            return
        task = {
            "task_id": generate_id("TSK"),
            "user_id": user_id,
            "title": title.strip(),
            "description": description.strip(),
            "priority": priority,
            "category": category,
            "status": "Pending",
            "created_at": now_iso(),
            "due_date": str(due_date) if due_date else "",
        }
        add_task(task)
        st.success("✅ Task added successfully!")
        st.rerun()


# ── Edit Task Modal (expander) ────────────────────────────────────────────

def _render_edit_form(task: dict, user_id: str) -> None:
    with st.form(f"edit_{task['task_id']}"):
        col1, col2 = st.columns(2)
        with col1:
            new_title = st.text_input("Title", value=task.get("title", ""))
            new_desc = st.text_area("Description", value=task.get("description", ""), height=80)
            new_prio = st.selectbox(
                "Priority",
                PRIORITIES,
                index=PRIORITIES.index(task.get("priority", "Medium")),
            )
        with col2:
            new_cat = st.selectbox(
                "Category",
                CATEGORIES,
                index=CATEGORIES.index(task.get("category", "Other"))
                if task.get("category", "Other") in CATEGORIES
                else 0,
            )
            due_val = None
            if task.get("due_date"):
                try:
                    due_val = date.fromisoformat(task["due_date"])
                except ValueError:
                    due_val = date.today()
            new_due = st.date_input("Due Date", value=due_val or date.today())
            new_status = st.selectbox(
                "Status",
                STATUSES,
                index=STATUSES.index(task.get("status", "Pending")),
            )

        save = st.form_submit_button("💾 Save Changes", type="primary", use_container_width=True)

    if save:
        ok, msg = validate_task_title(new_title)
        if not ok:
            st.error(msg)
            return
        update_task(
            task["task_id"],
            {
                "title": new_title.strip(),
                "description": new_desc.strip(),
                "priority": new_prio,
                "category": new_cat,
                "status": new_status,
                "due_date": str(new_due) if new_due else "",
                "updated_at": now_iso(),
            },
        )
        st.success("✅ Task updated!")
        st.rerun()


# ── Task Table ────────────────────────────────────────────────────────────

def _render_task_table(tasks: List[dict], user_id: str) -> None:
    st.markdown("<div class='section-title'>📋 Your Tasks</div>", unsafe_allow_html=True)

    if not tasks:
        st.markdown(
            "<div style='text-align:center;padding:3rem;color:#8888AA;'>"
            "<div style='font-size:3rem;'>📭</div>"
            "<p>No tasks yet. Add your first task above!</p>"
            "</div>",
            unsafe_allow_html=True,
        )
        return

    # Search / Filter row
    s1, s2, s3 = st.columns([3, 1, 1])
    with s1:
        search = st.text_input("🔍 Search tasks", placeholder="Search by title…", label_visibility="collapsed")
    with s2:
        filter_prio = st.selectbox("Priority", ["All"] + PRIORITIES, label_visibility="collapsed")
    with s3:
        filter_status = st.selectbox("Status", ["All"] + STATUSES, label_visibility="collapsed")

    filtered = tasks
    if search:
        search_l = search.lower()
        filtered = [t for t in filtered if search_l in t.get("title", "").lower() or search_l in t.get("description", "").lower()]
    if filter_prio != "All":
        filtered = [t for t in filtered if t.get("priority") == filter_prio]
    if filter_status != "All":
        filtered = [t for t in filtered if t.get("status") == filter_status]

    if not filtered:
        st.info("No tasks match your filters.")
        return

    # Render as HTML table header
    st.markdown(
        """
        <table class='task-table'>
          <thead>
            <tr>
              <th>#</th><th>Title</th><th>Category</th>
              <th>Priority</th><th>Status</th><th>Due Date</th><th>Actions</th>
            </tr>
          </thead>
        </table>
        """,
        unsafe_allow_html=True,
    )

    for idx, task in enumerate(filtered, 1):
        tid = task["task_id"]
        title_disp = truncate(task.get("title", ""), 45)
        due = format_date(task.get("due_date", "")) if task.get("due_date") else "—"

        # Row info
        cols = st.columns([0.3, 2, 1, 0.9, 0.9, 0.9, 2])
        cols[0].markdown(f"**{idx}**")
        cols[1].markdown(f"**{title_disp}**\n\n<small style='color:#8888AA;'>{truncate(task.get('description',''),50)}</small>", unsafe_allow_html=True)
        cols[2].markdown(f"🏷️ {task.get('category','')}")
        cols[3].markdown(priority_badge(task.get("priority", "Medium")), unsafe_allow_html=True)
        cols[4].markdown(status_badge(task.get("status", "Pending")), unsafe_allow_html=True)
        cols[5].markdown(due)

        with cols[6]:
            a1, a2, a3 = st.columns(3)
            # Complete
            with a1:
                if task.get("status") != "Completed":
                    if st.button("✅", key=f"complete_{tid}", help="Mark complete"):
                        update_task(tid, {"status": "Completed", "completed_at": now_iso()})
                        st.success("Marked complete!")
                        st.rerun()
            # Edit
            with a2:
                if st.button("✏️", key=f"edit_btn_{tid}", help="Edit task"):
                    st.session_state[f"editing_{tid}"] = not st.session_state.get(f"editing_{tid}", False)
                    st.rerun()
            # Delete → history
            with a3:
                if st.button("🗑️", key=f"delete_{tid}", help="Move to history"):
                    _move_to_history(task, user_id)
                    st.warning("🗑️ Task moved to history.")
                    st.rerun()

        # Inline edit form
        if st.session_state.get(f"editing_{tid}", False):
            with st.expander(f"✏️ Editing: {task.get('title','')}", expanded=True):
                _render_edit_form(task, user_id)

        st.markdown("<hr style='margin:4px 0;opacity:0.1;'>", unsafe_allow_html=True)


# ── Public entry ──────────────────────────────────────────────────────────

def show() -> None:
    user = get_current_user()
    if not user:
        st.error("Please log in.")
        return

    user_id = user["id"]

    # Welcome card
    st.markdown(
        f"""
        <div class="welcome-card animate-in">
          <h2>Hello, {user.get('name', 'User')} 👋</h2>
          <p>📅 {current_date_display()} &nbsp;|&nbsp; 🕐 {current_time_str()}</p>
        </div>
        """,
        unsafe_allow_html=True,
    )

    # Load tasks
    from utils.database import get_history_by_user
    tasks = _active_tasks(user_id)
    history = get_history_by_user(user_id)

    _render_stats(tasks, len(history))
    st.markdown("<br>", unsafe_allow_html=True)
    _render_charts(tasks)
    st.markdown("<br>", unsafe_allow_html=True)
    _render_add_form(user_id)
    st.markdown("<br>", unsafe_allow_html=True)
    _render_task_table(tasks, user_id)
