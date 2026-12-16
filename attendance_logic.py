"""Core logic for the CCCU Class Attendance Management System.

This module holds all the rules of the application (logging in, recording and
updating attendance, working out percentages). It does not import Streamlit,
so it can be tested on its own with pytest. The screens live in app.py.
"""

import hashlib
import hmac
from datetime import date

# Attendance statuses a lecturer can choose from.
PRESENT = "Present"
ABSENT = "Absent"
LATE = "Late"
VALID_STATUSES = (PRESENT, ABSENT, LATE)

# A late student still attended, so Present and Late both count towards
# the attendance percentage.
ATTENDED_STATUSES = (PRESENT, LATE)

# The two user roles.
LECTURER = "lecturer"
STUDENT = "student"


def hash_password(password):
    """Return the SHA-256 hash of a password so plain text is never stored."""
    return hashlib.sha256(password.encode("utf-8")).hexdigest()


class AttendanceStore:
    """Holds users and attendance sessions in memory (plain dictionaries)."""

    def __init__(self):
        """Create an empty store with no users and no sessions."""
        # username -> {"name": str, "role": str, "password_hash": str}
        self.users = {}
        # session_id -> {"title": str, "date": date, "records": {username: status}}
        self.sessions = {}
        self._next_session_id = 1

    # ---------- users and login ----------

    def add_user(self, username, name, role, password):
        """Add a lecturer or student account. Raises ValueError if invalid."""
        username = username.strip().lower()
        name = name.strip()
        if not username or not name or not password:
            raise ValueError("Username, name and password are all required.")
        if role not in (LECTURER, STUDENT):
            raise ValueError("Role must be 'lecturer' or 'student'.")
        if username in self.users:
            raise ValueError("That username already exists.")
        self.users[username] = {
            "name": name,
            "role": role,
            "password_hash": hash_password(password),
        }

    def authenticate(self, username, password):
        """Check a login. Returns the user's details, or None if it fails."""
        username = username.strip().lower()
        user = self.users.get(username)
        if user is None:
            return None
        if not hmac.compare_digest(user["password_hash"], hash_password(password)):
            return None
        return {"username": username, "name": user["name"], "role": user["role"]}

    def get_students(self):
        """Return every student as a list of {"username", "name"}, A to Z."""
        students = [
            {"username": username, "name": user["name"]}
            for username, user in self.users.items()
            if user["role"] == STUDENT
        ]
        return sorted(students, key=lambda student: student["name"].lower())

    # ---------- recording and updating attendance ----------

    def record_attendance(self, title, session_date, statuses):
        """Create a lecture session and record a status for every student.

        statuses is a dictionary of {student username: status}. Every student
        must be given exactly one valid status. Returns the new session id.
        """
        title = title.strip()
        if not title:
            raise ValueError("Please enter a session title.")
        if not isinstance(session_date, date):
            raise ValueError("Please choose a valid session date.")

        student_usernames = {student["username"] for student in self.get_students()}
        if not student_usernames:
            raise ValueError("There are no students to record attendance for.")
        if set(statuses) != student_usernames:
            raise ValueError("Every student must be given an attendance status.")
        for status in statuses.values():
            if status not in VALID_STATUSES:
                raise ValueError(f"'{status}' is not a valid attendance status.")

        for session in self.sessions.values():
            if (
                session["title"].lower() == title.lower()
                and session["date"] == session_date
            ):
                raise ValueError(
                    "Attendance for this session has already been recorded."
                )

        session_id = self._next_session_id
        self._next_session_id += 1
        self.sessions[session_id] = {
            "title": title,
            "date": session_date,
            "records": dict(statuses),
        }
        return session_id

    def update_attendance(self, session_id, username, new_status):
        """Correct one student's status in an existing session."""
        session = self.sessions.get(session_id)
        if session is None:
            raise ValueError("That session does not exist.")
        if username not in session["records"]:
            raise ValueError("That student has no record in this session.")
        if new_status not in VALID_STATUSES:
            raise ValueError(f"'{new_status}' is not a valid attendance status.")
        session["records"][username] = new_status

    # ---------- viewing attendance ----------

    def list_sessions(self):
        """Return all sessions, newest first, as a list of dictionaries."""
        sessions = [
            {"id": session_id, "title": session["title"], "date": session["date"]}
            for session_id, session in self.sessions.items()
        ]
        return sorted(sessions, key=lambda s: (s["date"], s["id"]), reverse=True)

    def get_session_records(self, session_id):
        """Return every student's status for one session (lecturer view)."""
        session = self.sessions.get(session_id)
        if session is None:
            raise ValueError("That session does not exist.")
        rows = []
        for student in self.get_students():
            status = session["records"].get(student["username"])
            if status is not None:
                rows.append(
                    {
                        "Username": student["username"],
                        "Student": student["name"],
                        "Status": status,
                    }
                )
        return rows

    def get_student_history(self, username):
        """Return one student's attendance across all sessions, oldest first."""
        history = []
        for _session_id, session in sorted(
            self.sessions.items(), key=lambda item: (item[1]["date"], item[0])
        ):
            status = session["records"].get(username)
            if status is not None:
                history.append(
                    {
                        "Date": session["date"].isoformat(),
                        "Session": session["title"],
                        "Status": status,
                    }
                )
        return history

    def get_student_summary(self, username):
        """Return counts and the attendance percentage for one student.

        The percentage is None when the student has no recorded sessions yet.
        """
        history = self.get_student_history(username)
        total = len(history)
        present = sum(1 for row in history if row["Status"] == PRESENT)
        late = sum(1 for row in history if row["Status"] == LATE)
        absent = sum(1 for row in history if row["Status"] == ABSENT)
        attended = sum(1 for row in history if row["Status"] in ATTENDED_STATUSES)
        if total == 0:
            percentage = None
        else:
            percentage = round(attended / total * 100, 1)
        return {
            "sessions": total,
            "present": present,
            "late": late,
            "absent": absent,
            "percentage": percentage,
        }

    def get_class_summary(self):
        """Return the summary for every student (lecturer view)."""
        rows = []
        for student in self.get_students():
            summary = self.get_student_summary(student["username"])
            rows.append(
                {
                    "Username": student["username"],
                    "Student": student["name"],
                    "Sessions": summary["sessions"],
                    "Present": summary["present"],
                    "Late": summary["late"],
                    "Absent": summary["absent"],
                    "Attendance %": summary["percentage"],
                }
            )
        return rows


# ---------- demo data ----------

DEMO_LECTURER = ("lecturer", "Demo Lecturer", "Lecturer@123")

DEMO_STUDENTS = [
    ("100188171", "Opeyemi Yusuff"),
    ("100178313", "Habib Salau"),
    ("100162015", "David Falana"),
    ("100202233", "Praise Ohuegbe"),
    ("100197332", "Joshua Suwli"),
    ("100190999", "Aftab Mohammed"),
]


def demo_password(student_id):
    """Demo password for a student: 'cccu' plus the last four digits of the ID."""
    return "cccu" + student_id[-4:]


def demo_credentials():
    """Return the demo logins so they can be shown on the login screen."""
    username, name, password = DEMO_LECTURER
    rows = [
        {"Role": "Lecturer", "Name": name, "Username": username, "Password": password}
    ]
    for student_id, student_name in DEMO_STUDENTS:
        rows.append(
            {
                "Role": "Student",
                "Name": student_name,
                "Username": student_id,
                "Password": demo_password(student_id),
            }
        )
    return rows


def create_demo_store():
    """Build a store with one lecturer, six students and two past sessions."""
    store = AttendanceStore()
    username, name, password = DEMO_LECTURER
    store.add_user(username, name, LECTURER, password)
    for student_id, student_name in DEMO_STUDENTS:
        store.add_user(student_id, student_name, STUDENT, demo_password(student_id))

    store.record_attendance(
        "Software Development Lecture 1",
        date(2026, 12, 1),
        {
            "100188171": PRESENT,
            "100178313": PRESENT,
            "100162015": LATE,
            "100202233": PRESENT,
            "100197332": ABSENT,
            "100190999": PRESENT,
        },
    )
    store.record_attendance(
        "Software Development Lecture 2",
        date(2026, 12, 3),
        {
            "100188171": PRESENT,
            "100178313": ABSENT,
            "100162015": PRESENT,
            "100202233": PRESENT,
            "100197332": LATE,
            "100190999": ABSENT,
        },
    )
    return store
