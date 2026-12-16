"""Streamlit screens for the CCCU Class Attendance Management System.

Run with:  streamlit run app.py
All the rules live in attendance_logic.py; this file only draws the screens.
"""

import datetime

import streamlit as st

from attendance_logic import (
    LECTURER,
    VALID_STATUSES,
    AttendanceStore,
    create_demo_store,
    demo_credentials,
)

st.set_page_config(page_title="CCCU Class Attendance", page_icon="✅")


@st.cache_resource
def get_store():
    """Create the data store once, so every browser session shares the same data."""
    return create_demo_store()


store: AttendanceStore = get_store()

if "user" not in st.session_state:
    st.session_state.user = None


# ---------- login ----------


def show_login_page():
    """Login screen for lecturers and students."""
    st.subheader("Login")
    with st.form("login_form"):
        username = st.text_input("Username")
        password = st.text_input("Password", type="password")
        submitted = st.form_submit_button("Log in")

    if submitted:
        if not username.strip() or not password:
            st.warning("Please enter your username and password.")
        else:
            user = store.authenticate(username, password)
            if user is None:
                st.error("Incorrect username or password.")
            else:
                st.session_state.user = user
                st.rerun()

    with st.expander("Demo accounts (for testing)"):
        st.dataframe(demo_credentials(), hide_index=True)


# ---------- lecturer screens ----------


def show_record_attendance_page():
    """Lecturer marks every student present, absent or late for a session."""
    st.header("Record Attendance")
    students = store.get_students()

    with st.form("record_form"):
        title = st.text_input(
            "Session title", placeholder="e.g. Software Development Lecture 3"
        )
        session_date = st.date_input("Session date", value=datetime.date.today())
        st.write("Mark each student:")
        statuses = {}
        for student in students:
            statuses[student["username"]] = st.radio(
                student["name"],
                VALID_STATUSES,
                horizontal=True,
                key="record_" + student["username"],
            )
        submitted = st.form_submit_button("Save attendance")

    if submitted:
        try:
            store.record_attendance(title, session_date, statuses)
            st.success("Attendance saved.")
        except ValueError as error:
            st.error(str(error))


def session_label(session):
    """Text shown for a session in the drop-down lists."""
    return f"{session['date'].isoformat()} - {session['title']}"


def show_update_attendance_page():
    """Lecturer corrects a mistake in a recorded session."""
    st.header("Update Attendance")
    sessions = store.list_sessions()
    if not sessions:
        st.info("No sessions have been recorded yet.")
        return

    labels = {session["id"]: session_label(session) for session in sessions}
    session_id = st.selectbox("Session", list(labels), format_func=labels.get)

    records = store.get_session_records(session_id)
    names = {row["Username"]: row["Student"] for row in records}
    username = st.selectbox("Student", list(names), format_func=names.get)
    new_status = st.selectbox("New status", VALID_STATUSES)

    if st.button("Update attendance"):
        try:
            store.update_attendance(session_id, username, new_status)
            st.success(f"{names[username]} is now marked {new_status}.")
        except ValueError as error:
            st.error(str(error))

    st.subheader("Current records for this session")
    st.dataframe(store.get_session_records(session_id), hide_index=True)


def show_history_page():
    """Lecturer reviews attendance by session or by student."""
    st.header("Attendance History")
    by_session_tab, by_student_tab = st.tabs(["By session", "By student"])

    with by_session_tab:
        sessions = store.list_sessions()
        if not sessions:
            st.info("No sessions have been recorded yet.")
        else:
            labels = {session["id"]: session_label(session) for session in sessions}
            session_id = st.selectbox(
                "Choose a session",
                list(labels),
                format_func=labels.get,
                key="history_session",
            )
            st.dataframe(store.get_session_records(session_id), hide_index=True)

    with by_student_tab:
        st.subheader("Attendance percentage for every student")
        st.dataframe(store.get_class_summary(), hide_index=True)

        students = store.get_students()
        names = {student["username"]: student["name"] for student in students}
        if names:
            username = st.selectbox(
                "View one student's records", list(names), format_func=names.get
            )
            history = store.get_student_history(username)
            if history:
                st.dataframe(history, hide_index=True)
            else:
                st.info("This student has no recorded sessions yet.")


# ---------- student screens ----------


def show_my_records_page():
    """Student views their own attendance history."""
    user = st.session_state.user
    st.header("My Attendance Records")
    history = store.get_student_history(user["username"])
    if history:
        st.dataframe(history, hide_index=True)
    else:
        st.info("No attendance has been recorded for you yet.")


def show_my_percentage_page():
    """Student views their own attendance percentage."""
    user = st.session_state.user
    st.header("My Attendance Percentage")
    summary = store.get_student_summary(user["username"])
    if summary["percentage"] is None:
        st.info("No attendance has been recorded for you yet.")
        return

    st.metric("Attendance percentage", f"{summary['percentage']}%")
    column_sessions, column_present, column_late, column_absent = st.columns(4)
    column_sessions.metric("Sessions", summary["sessions"])
    column_present.metric("Present", summary["present"])
    column_late.metric("Late", summary["late"])
    column_absent.metric("Absent", summary["absent"])
    st.caption("Late counts as attended.")


# ---------- main ----------

LECTURER_PAGES = {
    "Record Attendance": show_record_attendance_page,
    "Update Attendance": show_update_attendance_page,
    "Attendance History": show_history_page,
}

STUDENT_PAGES = {
    "My Attendance Records": show_my_records_page,
    "My Attendance Percentage": show_my_percentage_page,
}

st.title("CCCU Class Attendance Management System")

current_user = st.session_state.user
if current_user is None:
    show_login_page()
    st.stop()

with st.sidebar:
    st.write(f"Logged in as **{current_user['name']}** ({current_user['role']})")
    if st.button("Log out"):
        st.session_state.user = None
        st.rerun()

pages = LECTURER_PAGES if current_user["role"] == LECTURER else STUDENT_PAGES
selected_page = st.sidebar.radio("Menu", list(pages))
pages[selected_page]()
