
import streamlit as st

# CCCU STUDENT REGISTER
if "cccu_students" not in st.session_state:
    st.session_state.cccu_students = [
        ["100188171", "Opeyemi Yusuff", False],
        ["100178313", "Habib Salau", False],
        ["100162015", "David Falana", False],
        ["100202233", "Praise Ohuegbe", False],
        ["100197332", "Joshua Suwli", False],
        ["100190999", "Aftab Mohammed", False]
    ]

cccu_students = st.session_state.cccu_students

# FUNCTION TO CHECK STUDENT REGISTRATION
def check_student(student_id, name):
    for student in cccu_students:
        if student[0] == student_id and student[1].lower() == name.lower():
            return True
    return False


# PAGE TITLE
st.title("CCCU Student Class Check-In")
st.write("Canterbury Christ Church University")
st.divider()

# MENU
menu = st.sidebar.selectbox(
    "Select an option",
    [
        "Student Check-In",
        "View Student Records",
        "Attendance Percentage",
        "Add New Student",
        "Remove Student"
    ]
)

# 1. STUDENT CHECK-IN
if menu == "Student Check-In":
    st.header("Student Check-In")

    name = st.text_input("Enter your name")
    student_id = st.text_input("Enter your student ID")

    if st.button("Check In"):
        if name.strip() == "" or student_id.strip() == "":
            st.warning("Please enter your name and student ID.")

        elif check_student(student_id.strip(), name.strip()):
            for student in cccu_students:
                if student[0] == student_id.strip():
                    if student[2] == True:
                        st.warning("You have already checked in!")
                    else:
                        student[2] = True
                        st.success("ACCESS GRANTED")
                        st.write("Welcome to CCCU class,", name)

        else:
            st.error("ACCESS DENIED")
            st.write("You are not on the CCCU register.")


# 2. VIEW STUDENT RECORDS
elif menu == "View Student Records":
    st.header("CCCU Student Register")

    for student in cccu_students:
        if student[2] == True:
            status = "Present"
        else:
            status = "Absent"

        st.write("**Student ID:**", student[0])
        st.write("**Name:**", student[1])
        st.write("**Attendance:**", status)
        st.divider()


# 3. ATTENDANCE PERCENTAGE
elif menu == "Attendance Percentage":
    st.header("Attendance Report")

    total_students = len(cccu_students)
    present_students = 0

    for student in cccu_students:
        if student[2] == True:
            present_students += 1

    absent_students = total_students - present_students

    if total_students > 0:
        percentage = (present_students / total_students) * 100

        st.metric("Total Students", total_students)
        st.metric("Students Present", present_students)
        st.metric("Students Absent", absent_students)
        st.metric("Attendance Percentage", str(round(percentage, 2)) + "%")
    else:
        st.warning("No students registered.")


# 4. ADD NEW STUDENT
elif menu == "Add New Student":
    st.header("Add New Student")

    new_id = st.text_input("Enter new student ID")
    new_name = st.text_input("Enter student name")

    if st.button("Add Student"):
        if new_id.strip() == "" or new_name.strip() == "":
            st.warning("Please enter both student ID and name.")

        else:
            student_exists = False

            for student in cccu_students:
                if student[0] == new_id.strip():
                    student_exists = True

            if student_exists:
                st.error("Student ID already exists.")
            else:
                cccu_students.append(
                    [new_id.strip(), new_name.strip(), False]
                )
                st.success("Student added successfully!")


# 5. REMOVE STUDENT
elif menu == "Remove Student":
    st.header("Remove Student")

    remove_id = st.text_input("Enter student ID to remove")

    if st.button("Remove Student"):
        student_found = False

        for student in cccu_students:
            if student[0] == remove_id.strip():
                cccu_students.remove(student)
                student_found = True
                break

        if student_found:
            st.success("Student removed successfully!")
        else:
            st.error("Student not found.")
