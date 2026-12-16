# University Attendance Management System

A simple web application, built with Python and Streamlit, that lets lecturers record and review class attendance and lets students check their own attendance.

## Purpose

The main purpose of the system is to simplify and digitize the process of managing student attendance.

This will be done by:

- letting the lecturer record each student as **Present**, **Absent** or **Late** for every session.
- letting the lecturer update the system by adding or removing students, leading to correcting mistakes.
- keeping a history of every session, with an attendance percentage for each student;
- letting each student log in and see only their own attendance.

## Main features

**Lecturer**

- Log in with a username and password.
- **Record Attendance**: enter a session title and date, then mark every student Present, Absent or Late.
- **Update Attendance**: correct a student's status in a session that has already been recorded.
- **Attendance History**: review attendance by session, or by student with an attendance percentage for every student and each student's individual records.

**Student**

- Log in with a username and password.
- **My Attendance Records**: see their own status for every recorded session.
- **My Attendance Percentage**: see their own percentage, with the number of sessions and how many were Present, Late and Absent.

**For everyone**

- Password-protected login. Passwords are stored as hashes, never as plain text.
- Role-based menus: students cannot see or use the lecturer screens, and a student can only ever see their own records.
- Input checks with clear error messages (empty fields, wrong login, duplicate sessions, invalid statuses).

**How the percentage is worked out:** (Present + Late) ÷ number of sessions × 100, rounded to one decimal place. A late student still attended, so Late counts as attended.

## Technical requirements

- Python 3.10 or newer (developed and tested with Python 3.12)
- Streamlit 1.30 or newer
- pytest 7.0 or newer (only needed to run the tests)
- A modern web browser such as Chrome or Safari

No database or web server needs to be installed. All the packages are installed from `requirements.txt`.

## Project structure

| File | What it does |
| --- | --- |
| `app.py` | The Streamlit screens (login, lecturer pages, student pages). It only draws the interface. |
| `attendance_logic.py` | All the rules: logging in, recording and updating attendance, working out percentages. It does not use Streamlit, so it can be tested on its own. |
| `test_attendance_logic.py` | 14 automated pytest tests for the logic in `attendance_logic.py`. |
| `requirements.txt` | The Python packages the project needs. |

## Installation

1. **Get the code.** Clone the repository, or download it as a ZIP and unzip it:

   ```
   git clone <repository-url>
   ```

2. **Open a terminal in the project folder**, the one that contains `app.py`.

3. **Create a virtual environment** (recommended, so the packages stay inside this project):

   Windows (PowerShell):

   ```
   py -m venv .venv
   .venv\Scripts\Activate.ps1
   ```

   macOS or Linux:

   ```
   python3 -m venv .venv
   source .venv/bin/activate
   ```

4. **Install the packages:**

   ```
   pip install -r requirements.txt
   ```

## Running the application

From the project folder, run:

```
python -m streamlit run app.py
```

On Windows you can also use `py -m streamlit run app.py`.

The application opens in your browser at **http://localhost:8501**. If it does not open by itself, type that address into the browser. The first time you run Streamlit it may ask for an email address: leave it blank and press Enter.

To stop the application, click the terminal and press `Ctrl+C`.

> Run it with the command above. Starting `app.py` with an editor's normal "Run" button does not work, because Streamlit apps need `streamlit run`.

## Using the application

### Demo accounts

The application starts with demo data: one lecturer, six students and two past sessions. The same accounts are listed under **Demo accounts (for testing)** on the login screen.

| Role | Username | Password |
| --- | --- | --- |
| Lecturer | `lecturer` | `Lecturer@123` |
| Student (Opeyemi Yusuff) | `100188171` | `cccu8171` |
| Student (Habib Salau) | `100178313` | `cccu8313` |
| Student (David Falana) | `100162015` | `cccu2015` |
| Student (Praise Ohuegbe) | `100202233` | `cccu2233` |
| Student (Joshua Suwli) | `100197332` | `cccu7332` |
| Student (Aftab Mohammed) | `100190999` | `cccu0999` |

A student's password is `cccu` followed by the last four digits of their ID.

### As a lecturer

1. Enter the lecturer username and password on the login screen and click **Log in**.
2. Use the **Menu** on the left to choose a screen.
3. **Record Attendance**: type a session title (for example "Software Development Lecture 3"), pick the date, choose Present, Absent or Late for each student, then click **Save attendance**. The same title on the same date cannot be recorded twice.
4. **Update Attendance**: choose a session, choose a student, choose the new status and click **Update attendance**. The table underneath shows the current records for that session.
5. **Attendance History**: the **By session** tab shows who attended a chosen session. The **By student** tab shows every student's percentage and lets you pick one student to see their records.
6. Click **Log out** in the sidebar when you have finished.

### As a student

1. Log in with your student ID and password.
2. **My Attendance Records** shows your status for every recorded session.
3. **My Attendance Percentage** shows your percentage and how many sessions you were Present, Late and Absent.
4. Click **Log out** in the sidebar when you have finished.

## Running the tests

From the project folder:

```
python -m pytest
```

All 14 tests should pass. They cover logging in, recording and updating attendance, input validation, percentages and attendance history.

## Code quality

The code is formatted with **Black** and checked with **Ruff**. To check it yourself:

```
pip install black ruff
black --check .
ruff check .
```

The review and the results are recorded in `CODE_REVIEW.md`.

## Known limitations

- Data is held in Python dictionaries which it is not a safe place to store information. It is shared by everyone using the running application, but it is lost when the application restarts, and the demo data is loaded again.
- Passwords are hashed with plain SHA-256. That is fine for a demonstration but would need a salted, slow hash (such as bcrypt) in a real system.
- The demo passwords are written in the code and shown on the login screen. They are for demonstration only.
- Accounts are fixed in the code; there is no screen for creating or removing users.

## Deployment

Live application: _add the Streamlit Community Cloud link here once the app is deployed._

## Team

Commit Crew(Praise, Joshua, David, Habib, Matthew, Aftab)

## Access Instructions

This application can be accessed using this link : http://192.168.1.189:8501
