
import streamlit as st
import uuid
from datetime import date, timedelta

from modules.database import (
    init_db,
    create_note,
    list_notes,
    get_note,
    update_note,
    save_note_summary,
    delete_note,
    create_tasks,
    create_tasks_detailed,
    get_task_notes,
    list_tasks,
    update_task,
    delete_task,
    dashboard_stats,
)

from modules.agents.controller import agent
from modules.utils import parse_iso_date

from modules.ui import (
    load_styles,
    render_brand,
    render_page_header,
    render_metric_card,
    render_section_heading,
    render_badge,
)


st.set_page_config(
    page_title="TaskMind",
    layout="wide",
    initial_sidebar_state="expanded",
)

load_styles()
init_db()


# ==================================================
# HELPERS
# ==================================================

def format_date(value):
    if not value:
        return "No deadline"

    try:
        return date.fromisoformat(value).strftime("%d %b %Y")
    except (ValueError, TypeError):
        return str(value)


def valid_due_date(value):
    if not value:
        return True

    try:
        parse_iso_date(value)
        return True
    except (ValueError, TypeError):
        return False


def priority_style(priority):
    return {
        "High": "high",
        "Medium": "medium",
        "Low": "low",
    }.get(priority, "medium")


def status_style(status):
    return "completed" if status == "Completed" else "pending"


def render_empty_state(message):
    st.html(
        f'<div class="tm-empty">{message}</div>'
    )


def render_task_details(task):
    st.markdown(f"**{task['description']}**")

    col1, col2, col3 = st.columns(3)

    col1.caption(f"Owner: {task['owner'] or 'Not assigned'}")
    col2.caption(f"Due: {format_date(task['due_date'])}")
    col3.caption(f"Priority: {task['priority']}")

    badge1, badge2 = st.columns(2)

    with badge1:
        render_badge(
            task["priority"],
            priority_style(task["priority"]),
        )

    with badge2:
        render_badge(
            task["status"],
            status_style(task["status"]),
        )


# ==================================================
# NAVIGATION
# ==================================================

render_brand()

st.sidebar.markdown("---")

pages = {
    "Overview": "Dashboard",
    "Notes": "Smart Notes",
    "Tasks": "My Tasks",
    "Assistant": "AI Assistant",
    "Settings": "Settings",
}

selected_page = st.sidebar.radio(
    "Navigation",
    list(pages.keys()),
    label_visibility="collapsed",
)

page = pages[selected_page]


# ==================================================
# OVERVIEW
# ==================================================

if page == "Dashboard":

    today_date = date.today()
    today = today_date.isoformat()
    week_end = (today_date + timedelta(days=7)).isoformat()

    all_tasks = list_tasks()
    stats = dashboard_stats()

    total = stats["total"]
    pending = stats["pending"]
    completed = stats["completed"]
    overdue_count = stats["overdue"]

    render_page_header("Overview", "")

    st.caption(today_date.strftime("%A, %d %B %Y"))

    metric_cols = st.columns(4)

    with metric_cols[0]:
        render_metric_card("Total tasks", total)

    with metric_cols[1]:
        render_metric_card("Pending", pending)

    with metric_cols[2]:
        render_metric_card("Completed", completed)

    with metric_cols[3]:
        render_metric_card("Overdue", overdue_count)

    completion_rate = completed / total if total else 0

    progress_col, percentage_col = st.columns([4, 1])

    with progress_col:
        render_section_heading("Overall progress")
        st.progress(completion_rate)
        st.caption(f"{completed} of {total} completed")

    with percentage_col:
        st.metric(
            "Completion",
            f"{completion_rate * 100:.1f}%",
        )

    st.divider()

    overdue_tasks = [
        task for task in all_tasks
        if task["status"] != "Completed"
        and task["due_date"]
        and task["due_date"] < today
    ]

    due_today_tasks = [
        task for task in all_tasks
        if task["status"] != "Completed"
        and task["due_date"] == today
    ]

    next_seven_days_tasks = [
        task for task in all_tasks
        if task["status"] != "Completed"
        and task["due_date"]
        and today < task["due_date"] <= week_end
    ]

    high_priority_tasks = [
        task for task in all_tasks
        if task["priority"] == "High"
        and task["status"] != "Completed"
    ]

    for task_list in (
        overdue_tasks,
        due_today_tasks,
        next_seven_days_tasks,
        high_priority_tasks,
    ):
        task_list.sort(
            key=lambda task: task["due_date"] or "9999-12-31"
        )

    render_section_heading("Deadlines")

    deadline_cols = st.columns(3)

    deadline_values = [
        ("Due today", len(due_today_tasks)),
        ("Next 7 days", len(next_seven_days_tasks)),
        ("Overdue", len(overdue_tasks)),
    ]

    for col, (label, value) in zip(
        deadline_cols,
        deadline_values,
    ):
        with col:
            render_metric_card(label, value)

    st.divider()

    render_section_heading("Productivity")

    chart_col1, chart_col2 = st.columns(2)

    with chart_col1:
        with st.container(border=True):
            st.markdown("**Task status**")

            st.bar_chart(
                {
                    "Status": ["Pending", "Completed"],
                    "Tasks": [pending, completed],
                },
                x="Status",
                y="Tasks",
                color="#52c7b0",
            )

    with chart_col2:
        with st.container(border=True):
            st.markdown("**Priority distribution**")

            high_count = len(high_priority_tasks)

            medium_count = sum(
                1 for task in all_tasks
                if task["priority"] == "Medium"
                and task["status"] != "Completed"
            )

            low_count = sum(
                1 for task in all_tasks
                if task["priority"] == "Low"
                and task["status"] != "Completed"
            )

            st.bar_chart(
                {
                    "Priority": ["High", "Medium", "Low"],
                    "Tasks": [
                        high_count,
                        medium_count,
                        low_count,
                    ],
                },
                x="Priority",
                y="Tasks",
                color="#9a91ff",
            )

    st.divider()

    render_section_heading("Overdue tasks")

    if overdue_tasks:
        for task in overdue_tasks[:5]:
            with st.container(border=True):
                render_task_details(task)
    else:
        render_empty_state("No overdue tasks.")

    render_section_heading("High-priority tasks")

    if high_priority_tasks:
        for task in high_priority_tasks[:5]:
            with st.container(border=True):
                render_task_details(task)
    else:
        render_empty_state("No pending high-priority tasks.")

    render_section_heading("Coming up")

    upcoming_tasks = due_today_tasks + next_seven_days_tasks

    if upcoming_tasks:
        for task in upcoming_tasks[:6]:
            with st.container(border=True):
                render_task_details(task)
    else:
        render_empty_state("No upcoming deadlines.")

    with st.expander(f"All tasks ({total})"):
        if all_tasks:
            for task in all_tasks:
                with st.container(border=True):
                    render_task_details(task)
        else:
            render_empty_state("No tasks.")


# ==================================================
# NOTES
# ==================================================

elif page == "Smart Notes":

    render_page_header("Notes", "")

    render_section_heading("New note")

    with st.container(border=True):

        with st.form("new_note"):

            title = st.text_input("Title")

            content = st.text_area(
                "Content",
                height=190,
            )

            submitted = st.form_submit_button(
                "Save note",
                type="primary",
                use_container_width=True,
            )

    if submitted:
        if not content.strip():
            st.error("Please enter some note content.")
        else:
            note_id = create_note(
                title.strip() or "Untitled note",
                content.strip(),
            )

            st.session_state["active_note_id"] = note_id
            st.rerun()

    notes = list_notes()

    render_section_heading("Saved notes")

    if notes:

        choices = {
            f"{note['title']} — #{note['id']}": note["id"]
            for note in notes
        }

        labels = list(choices.keys())

        active_note_id = st.session_state.get("active_note_id")
        default_index = 0

        if active_note_id is not None:
            for index, label in enumerate(labels):
                if choices[label] == active_note_id:
                    default_index = index
                    break

        selected_label = st.selectbox(
            "Select a note",
            labels,
            index=default_index,
        )

        selected_id = choices[selected_label]
        note = get_note(selected_id)

        if note is None:
            st.error("The selected note could not be found.")
            st.stop()

        st.session_state["active_note_id"] = selected_id

        with st.expander("Edit note"):

            edit_title = st.text_input(
                "Title",
                value=note["title"],
                key=f"title_{selected_id}",
            )

            edit_content = st.text_area(
                "Content",
                value=note["content"],
                height=150,
                key=f"content_{selected_id}",
            )

            edit_col, delete_col = st.columns(2)

            with edit_col:
                if st.button(
                    "Save changes",
                    use_container_width=True,
                ):
                    if not edit_content.strip():
                        st.error("Note content cannot be empty.")
                    else:
                        update_note(
                            selected_id,
                            edit_title.strip() or "Untitled note",
                            edit_content.strip(),
                        )

                        st.rerun()

            with delete_col:
                if st.button(
                    "Delete note",
                    use_container_width=True,
                ):
                    delete_note(selected_id)

                    st.session_state.pop("analysis_result", None)
                    st.session_state.pop("analysis_note_id", None)
                    st.session_state.pop("active_note_id", None)

                    st.rerun()

        render_section_heading("Summary and action items")

        if st.button(
            "Generate summary and tasks",
            type="primary",
            use_container_width=True,
        ):

            try:
                with st.spinner("Analysing note..."):

                    result = agent.analyse_note(
                        note["content"],
                        provider="auto",
                    )

                st.session_state["analysis_result"] = result
                st.session_state["analysis_note_id"] = selected_id

                save_note_summary(
                    selected_id,
                    result.get("summary", ""),
                )

            except Exception as exc:
                st.error(f"Analysis failed: {exc}")

        result = st.session_state.get("analysis_result")

        if (
            result
            and st.session_state.get("analysis_note_id") == selected_id
        ):

            with st.container(border=True):
                st.markdown("**Summary**")
                st.write(
                    result.get("summary", "No summary available.")
                )

            extracted_tasks = result.get("tasks", [])

            render_section_heading(
                f"Suggested tasks ({len(extracted_tasks)})"
            )

            if not extracted_tasks:
                render_empty_state("No action items found.")

            else:

                approved = []

                for i, item in enumerate(extracted_tasks):

                    with st.container(border=True):

                        st.markdown(f"**Task {i + 1}**")

                        desc = st.text_input(
                            "Description",
                            item.get("description", ""),
                            key=f"desc_{selected_id}_{i}",
                        )

                        owner = st.text_input(
                            "Assigned to",
                            item.get("owner") or "",
                            key=f"owner_{selected_id}_{i}",
                        )

                        due = st.text_input(
                            "Due date (YYYY-MM-DD)",
                            item.get("due_date") or "",
                            key=f"due_{selected_id}_{i}",
                        )

                        priority_options = ["High", "Medium", "Low"]
                        item_priority = item.get("priority", "Medium")

                        priority_index = (
                            priority_options.index(item_priority)
                            if item_priority in priority_options
                            else 1
                        )

                        priority = st.selectbox(
                            "Priority",
                            priority_options,
                            index=priority_index,
                            key=f"priority_{selected_id}_{i}",
                        )

                        keep = st.checkbox(
                            "Add task",
                            value=True,
                            key=f"keep_{selected_id}_{i}",
                        )

                        if keep and desc.strip():
                            approved.append({
                                "description": desc.strip(),
                                "owner": owner.strip() or None,
                                "due_date": due.strip() or None,
                                "priority": priority,
                            })

                if st.button(
                    "Add selected tasks",
                    type="primary",
                    use_container_width=True,
                ):

                    valid = []
                    errors = []

                    for item in approved:
                        if not valid_due_date(item["due_date"]):
                            errors.append(
                                f"Invalid date for {item['description']}. "
                                "Use YYYY-MM-DD."
                            )
                        else:
                            valid.append(item)

                    if errors:
                        for error in errors:
                            st.error(error)

                    elif valid:

                        create_tasks_detailed(
                            valid,
                            note_id=selected_id,
                        )

                        st.session_state.pop("analysis_result", None)
                        st.session_state.pop("analysis_note_id", None)

                        st.rerun()

                    else:
                        st.warning("Select at least one task.")

    else:
        render_empty_state("No notes.")


# ==================================================
# TASKS
# ==================================================

elif page == "My Tasks":

    render_page_header("Tasks", "")

    with st.expander("Create task"):

        with st.form("manual_task"):

            desc = st.text_input("Description")
            owner = st.text_input("Assigned to")

            due = st.date_input(
                "Due date",
                value=None,
            )

            priority = st.selectbox(
                "Priority",
                ["High", "Medium", "Low"],
                index=1,
            )

            add = st.form_submit_button(
                "Create task",
                type="primary",
            )

        if add:
            if not desc.strip():
                st.error("Task description is required.")
            else:
                create_tasks([{
                    "description": desc.strip(),
                    "owner": owner.strip() or None,
                    "due_date": due.isoformat() if due else None,
                    "priority": priority,
                }])

                st.rerun()

    tasks = list_tasks()

    pending_tasks = [
        task for task in tasks
        if task["status"] == "Pending"
    ]

    completed_tasks = [
        task for task in tasks
        if task["status"] == "Completed"
    ]

    metric_cols = st.columns(3)

    with metric_cols[0]:
        render_metric_card("All tasks", len(tasks))

    with metric_cols[1]:
        render_metric_card("Pending", len(pending_tasks))

    with metric_cols[2]:
        render_metric_card("Completed", len(completed_tasks))

    render_section_heading("Filters")

    filter_col1, filter_col2 = st.columns(2)

    filter_status = filter_col1.selectbox(
        "Status",
        ["All", "Pending", "Completed"],
    )

    filter_priority = filter_col2.selectbox(
        "Priority",
        ["All", "High", "Medium", "Low"],
    )

    filtered_tasks = []

    for task in tasks:

        if (
            filter_status != "All"
            and task["status"] != filter_status
        ):
            continue

        if (
            filter_priority != "All"
            and task["priority"] != filter_priority
        ):
            continue

        filtered_tasks.append(task)

    st.caption(
        f"{len(filtered_tasks)} of {len(tasks)} tasks"
    )

    render_section_heading("Task list")

    if not filtered_tasks:
        render_empty_state("No matching tasks.")

    for task in filtered_tasks:

        with st.container(border=True):

            title_col, status_col = st.columns([4, 1])

            with title_col:
                st.markdown(f"**{task['description']}**")

            with status_col:
                render_badge(
                    task["status"],
                    status_style(task["status"]),
                )

            detail_cols = st.columns(3)

            detail_cols[0].caption(
                f"Owner: {task['owner'] or 'Not assigned'}"
            )

            detail_cols[1].caption(
                f"Due: {format_date(task['due_date'])}"
            )

            detail_cols[2].caption(
                f"Priority: {task['priority']}"
            )

            render_badge(
                task["priority"],
                priority_style(task["priority"]),
            )

            related_notes = get_task_notes(task["id"])

            if related_notes:
                note_titles = [
                    f"{note['title']} (#{note['id']})"
                    for note in related_notes
                ]

                st.caption(
                    "Related notes: " + ", ".join(note_titles)
                )

            action_col1, action_col2 = st.columns(2)

            new_status = (
                "Completed"
                if task["status"] == "Pending"
                else "Pending"
            )

            with action_col1:
                if st.button(
                    f"Mark {new_status}",
                    key=f"status_{task['id']}",
                    use_container_width=True,
                ):
                    update_task(
                        task["id"],
                        status=new_status,
                    )
                    st.rerun()

            with action_col2:
                if st.button(
                    "Delete",
                    key=f"delete_{task['id']}",
                    use_container_width=True,
                ):
                    delete_task(task["id"])
                    st.rerun()

            with st.expander("Edit task"):

                edit_desc = st.text_input(
                    "Description",
                    task["description"],
                    key=f"edit_desc_{task['id']}",
                )

                edit_owner = st.text_input(
                    "Assigned to",
                    task["owner"] or "",
                    key=f"edit_owner_{task['id']}",
                )

                edit_due = st.text_input(
                    "Due date (YYYY-MM-DD)",
                    task["due_date"] or "",
                    key=f"edit_due_{task['id']}",
                )

                priority_options = ["High", "Medium", "Low"]

                edit_priority = st.selectbox(
                    "Priority",
                    priority_options,
                    index=priority_options.index(task["priority"]),
                    key=f"edit_priority_{task['id']}",
                )

                if st.button(
                    "Save changes",
                    key=f"save_task_{task['id']}",
                    type="primary",
                ):

                    try:
                        if edit_due.strip():
                            parse_iso_date(edit_due.strip())

                        if not edit_desc.strip():
                            raise ValueError(
                                "Description is required."
                            )

                        update_task(
                            task["id"],
                            description=edit_desc.strip(),
                            owner=edit_owner.strip() or None,
                            due_date=edit_due.strip() or None,
                            priority=edit_priority,
                        )

                        st.rerun()

                    except ValueError as exc:
                        st.error(str(exc))


# ==================================================
# ASSISTANT
# ==================================================

elif page == "AI Assistant":

    render_page_header("Assistant", "")

    if "taskmind_conversation_id" not in st.session_state:
        st.session_state["taskmind_conversation_id"] = uuid.uuid4().hex

    if "taskmind_chat_history" not in st.session_state:
        st.session_state["taskmind_chat_history"] = []

    _, new_chat_col = st.columns([4, 1])

    with new_chat_col:
        if st.button(
            "New conversation",
            use_container_width=True,
        ):

            agent.reset_conversation(
                st.session_state["taskmind_conversation_id"]
            )

            st.session_state["taskmind_conversation_id"] = uuid.uuid4().hex
            st.session_state["taskmind_chat_history"] = []

            st.rerun()

    if not st.session_state["taskmind_chat_history"]:

        with st.container(border=True):

            suggestions = [
                "Summarise my current workload",
                "Which tasks are high priority?",
                "Show me overdue tasks",
                "What tasks are assigned to Sarah?",
            ]

            suggestion_cols = st.columns(2)

            for index, suggestion in enumerate(suggestions):

                with suggestion_cols[index % 2]:

                    if st.button(
                        suggestion,
                        key=f"suggestion_{index}",
                        use_container_width=True,
                    ):
                        st.session_state["pending_chat_question"] = suggestion
                        st.rerun()

    for message in st.session_state["taskmind_chat_history"]:

        with st.chat_message(message["role"]):
            st.markdown(message["content"])

            if (
                message["role"] == "assistant"
                and message.get("sources")
            ):
                with st.expander("Sources"):
                    for source in message["sources"]:
                        st.write("- " + source)

    question = st.chat_input("Ask about your notes or tasks...")

    pending_question = st.session_state.pop(
        "pending_chat_question",
        None,
    )

    if pending_question:
        question = pending_question

    if question:

        st.session_state["taskmind_chat_history"].append({
            "role": "user",
            "content": question,
        })

        with st.chat_message("user"):
            st.markdown(question)

        with st.chat_message("assistant"):

            try:
                with st.spinner("Preparing answer..."):

                    result = agent.answer_question(
                        question,
                        provider="auto",
                        conversation_id=(
                            st.session_state["taskmind_conversation_id"]
                        ),
                    )

                answer = result["answer"]
                sources = result.get("sources", [])

                st.markdown(answer)

                if sources:
                    with st.expander("Sources"):
                        for source in sources:
                            st.write("- " + source)

                st.session_state["taskmind_chat_history"].append({
                    "role": "assistant",
                    "content": answer,
                    "provider": result.get("provider", "native"),
                    "fallback_used": result.get("fallback_used", False),
                    "sources": sources,
                })

            except Exception as exc:

                error_message = f"Assistant error: {exc}"

                st.error(error_message)

                st.session_state["taskmind_chat_history"].append({
                    "role": "assistant",
                    "content": error_message,
                    "provider": "native",
                    "fallback_used": False,
                    "sources": [],
                })


# ==================================================
# SETTINGS
# ==================================================

elif page == "Settings":

    render_page_header("Settings", "")

    render_section_heading("Storage")

    with st.container(border=True):
        st.markdown("**SQLite database**")
        st.code("database/taskmind.db", language="text")

    render_section_heading("Processing")

    with st.container(border=True):

        st.markdown("**Local engine**")
        render_badge("Available offline", "completed")

        st.divider()

        st.markdown("**Google Gemini**")
        render_badge("Optional cloud service", "pending")

    render_section_heading("Privacy")

    with st.container(border=True):

        st.write(
            "Notes and tasks are stored in the local SQLite database."
        )

        st.write(
            "When cloud processing is enabled, relevant content may "
            "be sent to Google Gemini."
        )

        st.warning(
            "Keep your API key private. Do not publish your .env file."
        )

    render_section_heading("About")

    with st.container(border=True):
        st.markdown("**TaskMind**")
        st.caption("Version 1.0.0")
