
import streamlit as st

# ==================================
# CCCU REGISTERED STUDENTS
# ==================================

cccu_students = [
    "Opeyemi Yusuff",
    "Habib Salau",
    "David Falana",
    "Praise Ohuegbe",
    "Joshua Suwli",
    "aftab mohammed"
]

cccu_Id = [
    "100188171",
    "100178313",
    "100162015",
    "100202233",
    "100197332",
    "100190999"
]

# ==================================
# STORE ATTENDANCE
# ==================================

if "attendance_records" not in st.session_state:
    st.session_state.attendance_records = []

# ==================================
# PAGE TITLE
# ==================================

st.title("🎓 CCCU STUDENT CLASS CHECK-IN")

st.write("Student Attendance Verification System")

st.divider()

# ==================================
# STUDENT CHECK-IN
# ==================================

st.header("Student Check-In")

name = st.text_input("What is your name?")

student_id = st.text_input("What is your CCCU ID?")

if st.button("Check In"):

    if not name.strip() or not student_id.strip():

        st.warning("Please enter your name and student ID.")

    else:

        # Find matching student
        if name.strip().lower() in [
            student.lower() for student in cccu_students
        ]:

            index = next(
                i for i, student in enumerate(cccu_students)
                if student.lower() == name.strip().lower()
            )

            if cccu_Id[index] == student_id.strip():

                if student_id.strip() not in st.session_state.attendance_records:

                    st.session_state.attendance_records.append(
                        student_id.strip()
                    )

                    st.success("CHECK-IN SUCCESSFUL!")
                    st.write("Welcome,", cccu_students[index])
                    st.success("ACCESS GRANTED. You may enter the class.")

                else:

                    st.info("You have already checked in!")

            else:

                st.error("Incorrect student ID!")

        else:

            st.error("Student record not found!")

# ==================================
# VIEW STUDENT RECORDS
# ==================================

st.divider()

st.header("CCCU Student Records")

if st.button("View Student Records"):

    for i in range(len(cccu_students)):

        status = (
            "Present"
            if cccu_Id[i] in st.session_state.attendance_records
            else "Absent"
        )

        st.write("**Name:**", cccu_students[i])
        st.write("**Student ID:**", cccu_Id[i])

        if status == "Present":
            st.success("Attendance: PRESENT")
        else:
            st.warning("Attendance: ABSENT")

        st.divider()

# ==================================
# ATTENDANCE PERCENTAGE
# ==================================

st.header("Attendance Percentage")

if st.button("View Attendance Percentage"):

    total_students = len(cccu_students)

    present_students = len(
        st.session_state.attendance_records
    )

    absent_students = total_students - present_students

    if total_students > 0:

        percentage = (
            present_students / total_students
        ) * 100

        st.metric("Total Students", total_students)
        st.metric("Students Present", present_students)
        st.metric("Students Absent", absent_students)

        st.metric(
            "Attendance Percentage",
            f"{percentage:.2f}%"
        )

        st.progress(percentage / 100)

st.divider()

st.caption("CCCU Student Attendance Management System")
