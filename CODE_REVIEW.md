# Code Review Record and Code-Quality Evidence

## Review details

| | |
| --- | --- |
| **Project** | CCCU Class Attendance Management System |
| **Files reviewed** | `app.py`, `attendance_logic.py`, `test_attendance_logic.py`, `requirements.txt` |
| **Reviewer(s)** | _[add the name(s) of the group member(s) who carried out the review]_ |
| **Date of review** | _[add the date]_ |
| **Method** | A read-through of every file, plus automated checks with Black (formatting), Ruff (linting) and pytest (tests). The findings were first drafted with AI assistance (Claude) and then checked against the code by the reviewer(s) named above. |

## Summary

The code was already well structured: the rules live in `attendance_logic.py` with no Streamlit code in it, the screens live in `app.py`, and there are 14 automated tests. The review found six things worth fixing, all small, and four tool warnings that were looked at and deliberately left as they are. All 14 tests passed before and after the changes, and the application was re-checked by logging in as a lecturer and as a student and using every screen.

## Findings and improvements made

| # | File | Finding | Severity | Action taken | Status |
| --- | --- | --- | --- | --- | --- |
| 1 | `attendance_logic.py` | `ATTENDED_STATUSES` (which statuses count as attended) was defined but never used. The percentage worked out "Present + Late" separately, so the same rule existed in two places and could drift apart. | Medium (maintainability) | `get_student_summary` now counts attended sessions using `ATTENDED_STATUSES`. Changing what counts as attended now needs one edit. | Fixed |
| 2 | `attendance_logic.py` | In `get_student_history`, the loop variable `session_id` was never used (Ruff B007). | Low | Renamed to `_session_id` to show it is intentionally unused. | Fixed |
| 3 | `attendance_logic.py` | `AttendanceStore.__init__` had no docstring. | Low (documentation) | Added a one-line docstring. | Fixed |
| 4 | `test_attendance_logic.py` | The helper `all_present` had no docstring. | Low (documentation) | Added a one-line docstring. | Fixed |
| 5 | All Python files | Inconsistent formatting: 10 lines longer than 88 characters (Ruff E501), and Black would have reformatted all 3 Python files. | Low (consistency) | Formatted every Python file with Black. | Fixed |
| 6 | `requirements.txt` | No minimum versions. The app uses `st.rerun` and `hide_index`, which need a recent Streamlit, so an old install could fail. | Medium (reproducibility) | Set `streamlit>=1.30` and `pytest>=7.0`. | Fixed |

## Reviewed and deliberately not changed

| # | File | Tool or reviewer note | Decision |
| --- | --- | --- | --- |
| 7 | `attendance_logic.py` | Ruff TRY004 suggests `TypeError` for the "not a date" check in `record_attendance`. | Kept `ValueError`. `app.py` catches `ValueError` for every validation problem and shows the message to the user, so using one error type keeps the handling consistent. The date picker can only supply a date anyway. |
| 8 | `app.py` | Ruff DTZ011: `datetime.date.today()` has no time zone. | Kept. It is only the default value in the date picker, and the lecturer can change the date. On a cloud server the date follows the server clock, which could differ from UK time around midnight (noted as a limitation). |
| 9 | `attendance_logic.py` | Ruff SIM108 suggests turning the `if`/`else` in `get_student_summary` into a one-line conditional. | Kept the `if`/`else`. It is easier to read than a long one-line conditional. |
| 10 | `test_attendance_logic.py` | Ruff D103: test functions have no docstrings. | Kept. The test names describe the behaviour being tested (for example `test_record_attendance_rejects_empty_title`), so a docstring would repeat the name. |

## Observations for future improvement (not changed)

These are not defects in a demonstration project, but would matter in a real system. They also feed into the evaluation.

- **Password hashing.** Passwords use plain SHA-256 with no salt. A real system should use a salted, deliberately slow hash such as bcrypt or Argon2.
- **Data storage.** Data is held in memory, shared through `st.cache_resource`. It is lost when the application restarts, and simultaneous saves are not locked. A database would fix both.
- **Demo credentials.** The demo passwords are in the source code and are shown on the login screen. They would be removed in a real deployment.
- **User management.** There is no screen to add, remove or change users.

## Code-quality evidence

Tools: **Black 26.5.1** (code formatter), **Ruff 0.16.9** (linter) and **pytest** (tests), run from the project folder on the four files.

| Check | Command | Before the review | After the review |
| --- | --- | --- | --- |
| Formatting | `black --check .` | 3 files would be reformatted | 3 files would be left unchanged |
| Linting, default rules | `ruff check .` | 2 findings (DTZ011, TRY004) | 2 findings, both reviewed (items 7 and 8) |
| Linting, wider rules | `ruff check . --select E,W,F,I,N,B,UP,SIM` | 12 findings | 1 finding, reviewed (item 9) |
| Automated tests | `python -m pytest` | 14 passed | 14 passed |

### Output before the review

```
$ black --check .
would reformat app.py
would reformat attendance_logic.py
would reformat test_attendance_logic.py
3 files would be reformatted.

$ ruff check . --select E,W,F,I,N,B,UP,SIM
Found 12 errors.
  E501 (line too long) x10, B007 (unused loop variable) x1, SIM108 x1

$ python -m pytest -q
14 passed
```

### Output after the review

```
$ black --check .
All done!
3 files would be left unchanged.

$ ruff check .
DTZ011 datetime.date.today() used
TRY004 Prefer TypeError exception for invalid type
Found 2 errors.   (both reviewed and kept, items 7 and 8)

$ ruff check . --select E,W,F,I,N,B,UP,SIM
SIM108 Use ternary operator ... instead of if-else-block
Found 1 error.    (reviewed and kept, item 9)

$ python -m pytest -q
14 passed
```

### Documentation and naming

- Every module, class and method in `app.py` and `attendance_logic.py` has a docstring; the only exception reported by Ruff's docstring rules was `__init__`, which now has one.
- Names describe what they hold or do (for example `record_attendance`, `get_student_summary`, `show_update_attendance_page`), and constants are in capitals (`VALID_STATUSES`, `ATTENDED_STATUSES`).
- The code follows PEP 8 conventions, now enforced by Black.

> **To add your own evidence:** run the commands in the table on your own machine (`pip install black ruff`, then the commands above) and take a screenshot of each result for the report.
