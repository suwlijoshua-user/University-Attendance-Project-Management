
import sqlite3
from datetime import datetime, date

# =====================================
# CCCU STUDENT CLASS CHECK-IN DATABASE
# =====================================

conn = sqlite3.connect("cccu_attendance.db")
cursor = conn.cursor()

# Enable foreign key support
cursor.execute("PRAGMA foreign_keys = ON")

# Create Students Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS students (
    student_id TEXT PRIMARY KEY,
    name TEXT NOT NULL
)
""")

# Create Attendance Table
cursor.execute("""
CREATE TABLE IF NOT EXISTS attendance (
    attendance_id INTEGER PRIMARY KEY AUTOINCREMENT,
    student_id TEXT NOT NULL,
    check_in_date TEXT NOT NULL,
    check_in_time TEXT NOT NULL,
    FOREIGN KEY (student_id) REFERENCES students(student_id),
    UNIQUE(student_id, check_in_date)
)
""")

# Initial CCCU student records
# Replace these examples with authorised student records
cccu_students = [
    ("100000001", "John Smith"),
    ("100000002", "Mary Jones"),
    ("100000003", "David Brown"),
    ("100000004", "Sarah Wilson")
]

# Insert initial students into database
cursor.executemany("""
INSERT OR IGNORE INTO students (student_id, name)
VALUES (?, ?)
""", cccu_students)

conn.commit()


# =====================================
# FUNCTION 1: STUDENT CHECK-IN
# =====================================

def student_check_in():

    name = input("What is your name?: ").strip()
    student_id = input("What is your ID?: ").strip()

    if name == "" or student_id == "":
        print("Please enter both your name and student ID.")
        return

    cursor.execute("""
    SELECT * FROM students
    WHERE student_id = ? AND LOWER(name) = LOWER(?)
    """, (student_id, name))

    student = cursor.fetchone()

    if student:

        today = date.today().isoformat()
        current_time = datetime.now().strftime("%H:%M:%S")

        try:
            cursor.execute("""
            INSERT INTO attendance
            (student_id, check_in_date, check_in_time)
            VALUES (?, ?, ?)
            """, (student_id, today, current_time))

            conn.commit()

            print("\nCheck-in successful!")
            print("Welcome,", student[1])
            print("Date:", today)
            print("Time:", current_time)

        except sqlite3.IntegrityError:
            print("\nYou have already checked in today!")

    else:
        print("\nIncorrect name or student ID!")
        print("Access denied. Please contact your lecturer.")


# =====================================
# FUNCTION 2: VIEW STUDENT RECORDS
# =====================================

def view_student_records():

    print("\n======= CCCU STUDENT RECORDS =======")

    today = date.today().isoformat()

    cursor.execute("""
    SELECT students.student_id,
           students.name,
           CASE
               WHEN attendance.student_id IS NOT NULL
               THEN 'Present'
               ELSE 'Absent'
           END
    FROM students
    LEFT JOIN attendance
    ON students.student_id = attendance.student_id
    AND attendance.check_in_date = ?
    """, (today,))

    records = cursor.fetchall()

    if records:
        for record in records:
            print("\nStudent ID:", record[0])
            print("Name:", record[1])
            print("Attendance:", record[2])
            print("--------------------------------")
    else:
        print("No student records available.")


# =====================================
# FUNCTION 3: ATTENDANCE PERCENTAGE
# =====================================

def attendance_percentage():

    today = date.today().isoformat()

    cursor.execute("SELECT COUNT(*) FROM students")
    total_students = cursor.fetchone()[0]

    cursor.execute("""
    SELECT COUNT(DISTINCT student_id)
    FROM attendance
    WHERE check_in_date = ?
    """, (today,))

    present_students = cursor.fetchone()[0]

    absent_students = total_students - present_students

    if total_students > 0:

        percentage = (
            present_students / total_students
        ) * 100

        print("\n======= ATTENDANCE REPORT =======")
        print("Date:", today)
        print("Total Students:", total_students)
        print("Students Present:", present_students)
        print("Students Absent:", absent_students)
        print("Attendance Percentage:",
              round(percentage, 2), "%")

    else:
        print("No student records available.")


# =====================================
# FUNCTION 4: ATTENDANCE HISTORY
# =====================================

def attendance_history():

    print("\n======= ATTENDANCE HISTORY =======")

    cursor.execute("""
    SELECT students.name,
           attendance.student_id,
           attendance.check_in_date,
           attendance.check_in_time
    FROM attendance
    JOIN students
    ON attendance.student_id = students.student_id
    ORDER BY attendance.check_in_date DESC,
             attendance.check_in_time DESC
    """)

    history = cursor.fetchall()

    if history:
        for record in history:
            print("\nName:", record[0])
            print("Student ID:", record[1])
            print("Date:", record[2])
            print("Time:", record[3])
            print("--------------------------------")
    else:
        print("No attendance records found.")


# =====================================
# FUNCTION 5: ADD NEW STUDENT
# =====================================

def add_student():

    print("\n======= ADD NEW CCCU STUDENT =======")

    student_id = input("Enter student ID: ").strip()
    name = input("Enter student full name: ").strip()

    if student_id == "" or name == "":
        print("Error: Student ID and name are required.")
        return

    try:
        cursor.execute("""
        INSERT INTO students (student_id, name)
        VALUES (?, ?)
        """, (student_id, name))

        conn.commit()

        print("\nStudent added successfully!")
        print("Student name:", name)
        print("Student ID:", student_id)

    except sqlite3.IntegrityError:
        print("\nThis student ID already exists.")


# =====================================
# FUNCTION 6: REMOVE STUDENT
# =====================================

def remove_student():

    print("\n======= REMOVE CCCU STUDENT =======")

    student_id = input("Enter student ID to remove: ").strip()

    if student_id == "":
        print("Please enter a student ID.")
        return

    cursor.execute("""
    SELECT * FROM students
    WHERE student_id = ?
    """, (student_id,))

    student = cursor.fetchone()

    if student:

        confirm = input(
            "Are you sure you want to remove "
            + student[1] + "? (yes/no): "
        ).strip().lower()

        if confirm == "yes":

            # Remove attendance records first
            cursor.execute("""
            DELETE FROM attendance
            WHERE student_id = ?
            """, (student_id,))

            # Remove student
            cursor.execute("""
            DELETE FROM students
            WHERE student_id = ?
            """, (student_id,))

            conn.commit()

            print("Student removed successfully!")

        else:
            print("Removal cancelled.")

    else:
        print("Student ID not found.")


# =====================================
# MAIN PROGRAM
# =====================================

try:

    while True:

        print("\n===================================")
        print(" CANTERBURY CHRIST CHURCH UNIVERSITY")
        print(" CCCU STUDENT CLASS CHECK-IN")
        print("===================================")

        print("1. Student Check-In")
        print("2. View Student Records")
        print("3. View Attendance Percentage")
        print("4. View Attendance History")
        print("5. Exit")
        print("6. Add New Student")
        print("7. Remove Student")

        choice = input("\nSelect an option (1-7): ").strip()

        if choice == "1":
            student_check_in()

        elif choice == "2":
            view_student_records()

        elif choice == "3":
            attendance_percentage()

        elif choice == "4":
            attendance_history()

        elif choice == "5":
            print("\nThank you for using CCCU Check-In System!")
            break

        elif choice == "6":
            add_student()

        elif choice == "7":
            remove_student()

        else:
            print("\nInvalid option. Please choose between 1 and 7.")

finally:
    conn.close()
    print("Database connection closed.")
