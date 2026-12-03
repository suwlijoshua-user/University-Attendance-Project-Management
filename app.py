import streamlit as st
cccu_students = ["Opeyemi Yusuff", "Habib Salau","David Falana","Praise Ohuegbe","Joshua Suwli","aftab mohammed"]
cccu_Id = ["100188171", "100178313", "100162015","100202233","100197332","100190999"]

# Store attendance records
attendance_records = []

print("===================================")
print("   CCCU STUDENT CLASS CHECK-IN")
print("===================================")

while True:
    print("\n1. Student Check-In")
    print("2. View Student Records")
    print("3. View Attendance Percentage")
    print("4. Exit")

    choice = input("\nSelect an option: ")

    if choice == "1":
        name = input("What is your name?: ").strip()
        student_id = input("What is your ID?: ").strip()

        if name in cccu_students and student_id in cccu_Id:
            index = cccu_students.index(name)

            if cccu_Id[index] == student_id:
                if name not in attendance_records:
                    attendance_records.append(name)
                    print("\nCheck-in successful!")
                    print("Welcome,", name)
                else:
                    print("\nYou have already checked in!")
            else:
                print("\nIncorrect student ID!")

        else:
            print("\nStudent record not found!")

    elif choice == "2":
        print("\n======= CCCU STUDENT RECORDS =======")

        for i in range(len(cccu_students)):
            status = "Present" if cccu_students[i] in attendance_records else "Absent"

            print("\nName:", cccu_students[i])
            print("Student ID:", cccu_Id[i])
            print("Attendance:", status)

    elif choice == "3":
        total_students = len(cccu_students)
        present_students = len(attendance_records)

        if total_students > 0:
            percentage = (present_students / total_students) * 100

            print("\n======= ATTENDANCE REPORT =======")
            print("Total Students:", total_students)
            print("Students Present:", present_students)
            print("Students Absent:", total_students - present_students)
            print("Attendance Percentage:", round(percentage, 2), "%")
        else:
            print("No student records available.")

    elif choice == "4":
        print("\nThank you for using CCCU Check-In System!")
        break

    else:
        print("\nInvalid option. Please try again.")
