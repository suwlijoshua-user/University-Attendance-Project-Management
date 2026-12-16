"""Automated tests for attendance_logic.py. Run with:  pytest"""

from datetime import date

import pytest

from attendance_logic import (
    ABSENT,
    LATE,
    LECTURER,
    PRESENT,
    STUDENT,
    AttendanceStore,
    create_demo_store,
)


@pytest.fixture
def store():
    """A small store with one lecturer and three students."""
    store = AttendanceStore()
    store.add_user("lect", "Ms Lecturer", LECTURER, "Secret1")
    store.add_user("s1", "Ann", STUDENT, "pass1")
    store.add_user("s2", "Ben", STUDENT, "pass2")
    store.add_user("s3", "Cat", STUDENT, "pass3")
    return store


def all_present():
    """Return a status for each fixture student, all marked present."""
    return {"s1": PRESENT, "s2": PRESENT, "s3": PRESENT}


# ---------- login ----------


def test_login_succeeds_with_correct_details(store):
    user = store.authenticate("s1", "pass1")
    assert user == {"username": "s1", "name": "Ann", "role": STUDENT}


def test_login_fails_with_wrong_password_or_unknown_user(store):
    assert store.authenticate("s1", "wrong") is None
    assert store.authenticate("nobody", "pass1") is None
    assert store.authenticate("s1", "") is None


def test_passwords_are_not_stored_in_plain_text(store):
    assert store.users["s1"]["password_hash"] != "pass1"


# ---------- recording and updating ----------


def test_record_attendance_saves_statuses(store):
    statuses = {"s1": PRESENT, "s2": ABSENT, "s3": LATE}
    session_id = store.record_attendance("Lecture 1", date(2026, 12, 1), statuses)
    saved = {
        row["Username"]: row["Status"] for row in store.get_session_records(session_id)
    }
    assert saved == statuses


def test_record_attendance_rejects_empty_title(store):
    with pytest.raises(ValueError):
        store.record_attendance("   ", date(2026, 12, 1), all_present())


def test_record_attendance_rejects_invalid_status(store):
    statuses = {"s1": PRESENT, "s2": "Holiday", "s3": PRESENT}
    with pytest.raises(ValueError):
        store.record_attendance("Lecture 1", date(2026, 12, 1), statuses)


def test_record_attendance_rejects_missing_student(store):
    with pytest.raises(ValueError):
        store.record_attendance("Lecture 1", date(2026, 12, 1), {"s1": PRESENT})


def test_record_attendance_rejects_duplicate_session(store):
    store.record_attendance("Lecture 1", date(2026, 12, 1), all_present())
    with pytest.raises(ValueError):
        store.record_attendance("lecture 1", date(2026, 12, 1), all_present())


def test_update_attendance_corrects_a_mistake(store):
    session_id = store.record_attendance("Lecture 1", date(2026, 12, 1), all_present())
    store.update_attendance(session_id, "s2", ABSENT)
    assert store.get_student_history("s2")[0]["Status"] == ABSENT


def test_update_attendance_rejects_bad_input(store):
    session_id = store.record_attendance("Lecture 1", date(2026, 12, 1), all_present())
    with pytest.raises(ValueError):
        store.update_attendance(999, "s1", ABSENT)
    with pytest.raises(ValueError):
        store.update_attendance(session_id, "nobody", ABSENT)
    with pytest.raises(ValueError):
        store.update_attendance(session_id, "s1", "Holiday")


# ---------- percentages and history ----------


def test_percentage_counts_present_and_late_as_attended(store):
    store.record_attendance(
        "L1", date(2026, 12, 1), {"s1": PRESENT, "s2": ABSENT, "s3": PRESENT}
    )
    store.record_attendance(
        "L2", date(2026, 12, 2), {"s1": LATE, "s2": ABSENT, "s3": PRESENT}
    )
    store.record_attendance(
        "L3", date(2026, 12, 3), {"s1": ABSENT, "s2": PRESENT, "s3": PRESENT}
    )
    assert store.get_student_summary("s1")["percentage"] == pytest.approx(66.7)
    assert store.get_student_summary("s2")["percentage"] == pytest.approx(33.3)
    assert store.get_student_summary("s3")["percentage"] == 100.0


def test_percentage_is_none_before_any_session(store):
    assert store.get_student_summary("s1")["percentage"] is None


def test_student_history_is_in_date_order_and_only_their_own(store):
    store.record_attendance("Later", date(2026, 12, 5), all_present())
    store.record_attendance(
        "Earlier", date(2026, 12, 1), {"s1": ABSENT, "s2": PRESENT, "s3": PRESENT}
    )
    history = store.get_student_history("s1")
    assert [row["Session"] for row in history] == ["Earlier", "Later"]
    assert [row["Status"] for row in history] == [ABSENT, PRESENT]


def test_demo_store_has_users_and_sessions():
    demo = create_demo_store()
    assert demo.authenticate("lecturer", "Lecturer@123")["role"] == LECTURER
    assert len(demo.get_students()) == 6
    assert len(demo.list_sessions()) == 2
