# Student Management System · Project plan

## 1. Overview

The college office needs a single record for each student so staff can stop reconciling spreadsheets.<br>
An admin will create a student record and login account together, manage courses and enrollments, and record attendance and marks.<br>
Students will sign in to view their own profile, courses and results. Flask will enforce access to each record.<br>
The live demo will follow one new student from registration to the results they can see after signing in.

**Status** · Implementation in progress. Core routes and screens are present; release verification and the outstanding items in the progress log remain open.

[Scope](#2-scope-and-time-budget) · [Technical decisions](#3-technical-decisions) · [Milestones](#4-milestones) · [Verification](#5-verification-and-demo) · [Risks](#6-risks-and-open-points) · [Progress log](#7-progress-log)

## 2. Scope and time budget

This plan covers **22 Must, 15 Should and 3 Could requirements**. The full estimate is **19 h 35 min** of focused work, including verification and demo preparation. Use the two-day lab's 10-hour mark as a checkpoint. The Must milestones and release checks together take an estimated 12 h 55 min. Allow additional time for debugging and review.

| Order | Working result | Estimate | Cumulative |
|---|---|---:|---:|
| M0–M3 | Health check, sign-in, profile, dashboard and student search | 4 h 50 min | 4 h 50 min |
| M4–M7 | Student lifecycle, catalog, enrollment, portal and complete student detail | 6 h 05 min | 10 h 55 min |
| M8–M10 | Filters, recent additions, attendance and marks entry with student views | 3 h 25 min | 14 h 20 min |
| M11–M12 | Password changes, unenrollment and guarded course deletion | 1 h 40 min | 16 h |
| M13–M14 | Sorting, filtered CSV and department bars | 1 h 35 min | 17 h 35 min |
| M15 | Release checks, documentation and rehearsal | 2 h | **19 h 35 min** |

**If time runs short** · Keep the release checks. Defer M14 and M13 first, then M12, M11 and the recent-student panel in M8. Preserve filters, attendance and marks for the demo as long as possible. If further cuts are unavoidable, defer M10 then M9 and record the missed demo steps and tests. Keep M7's read-only summaries because FR-STU-06 needs them. Report any outstanding Must as incomplete. Never count a deferred test as passed.

The tables use the wording in [requirements §5](requirements.md). Each row points to the milestone that verifies it. In the milestones, quoted acceptance criteria come from that document. “Derived checks” are proposed ways to test requirements without an explicit acceptance paragraph. Section references inside copied criteria refer to `requirements.md`.

### Must (22)

| FR ID | Requirement | Check in |
|---|---|---|
| FR-AUTH-01 | User logs in with email + password | [M1](#m1-sign-in-and-restore-the-right-account-105-min) |
| FR-AUTH-02 | Session persists across page reload until the token expires (60 min) | [M1](#m1-sign-in-and-restore-the-right-account-105-min) |
| FR-AUTH-03 | User can log out; session data is cleared | [M1](#m1-sign-in-and-restore-the-right-account-105-min) |
| FR-AUTH-04 | Role-based access on both API and UI routes | [M3](#m3-find-a-student-60-min) |
| FR-AUTH-05 | Deactivated users cannot log in | [M1](#m1-sign-in-and-restore-the-right-account-105-min) |
| FR-STU-01 | Create a student record (this also creates their login account) | [M4](#m4-register-and-maintain-a-student-110-min) |
| FR-STU-02 | List students with pagination (10 per page) | [M3](#m3-find-a-student-60-min) |
| FR-STU-03 | Search by name, roll number or email (case-insensitive) | [M3](#m3-find-a-student-60-min) |
| FR-STU-06 | View a student detail page (profile, courses, attendance, marks) | [M7](#m7-complete-the-student-record-with-academic-history-105-min) |
| FR-STU-07 | Edit a student (roll number cannot change) | [M4](#m4-register-and-maintain-a-student-110-min) |
| FR-STU-08 | Deactivate / reactivate a student (no hard delete) | [M4](#m4-register-and-maintain-a-student-110-min) |
| FR-CRS-01 | Create a course (code, title, credits, department, semester, description) | [M5](#m5-manage-the-course-catalog-75-min) |
| FR-CRS-02 | List, search (code/title) and filter (department, semester) courses | [M5](#m5-manage-the-course-catalog-75-min) |
| FR-CRS-03 | Course detail page with the list of enrolled students | [M5](#m5-manage-the-course-catalog-75-min) |
| FR-CRS-04 | Edit a course (code cannot change) | [M5](#m5-manage-the-course-catalog-75-min) |
| FR-ENR-01 | Enroll a student in a course (from the course page) | [M6](#m6-enroll-a-student-and-verify-both-views-75-min) |
| FR-ENR-02 | Prevent duplicate enrollment | [M6](#m6-enroll-a-student-and-verify-both-views-75-min) |
| FR-ENR-03 | Only active students can be enrolled | [M6](#m6-enroll-a-student-and-verify-both-views-75-min) |
| FR-PRT-01 | Student sees own profile (read-only) | [M1](#m1-sign-in-and-restore-the-right-account-105-min) |
| FR-PRT-02 | Student sees own enrolled courses | [M6](#m6-enroll-a-student-and-verify-both-views-75-min) |
| FR-PRT-05 | A student can never read another student's data | [M6](#m6-enroll-a-student-and-verify-both-views-75-min) |
| FR-DSH-01 | Stat cards: active students, courses, enrollments, departments | [M2](#m2-show-real-dashboard-totals-75-min) |

### Should (15)

| FR ID | Requirement | Check in |
|---|---|---|
| FR-AUTH-06 | User can change own password | [M11](#m11-change-the-signed-in-users-password-40-min) |
| FR-STU-04 | Filter by department, semester and status | [M8](#m8-filter-the-directory-and-show-recent-additions-45-min) |
| FR-CRS-05 | Delete a course only if it has no enrollments | [M12](#m12-remove-enrollments-and-empty-courses-safely-60-min) |
| FR-ENR-04 | Unenroll a student (also removes their attendance and marks for that course) | [M12](#m12-remove-enrollments-and-empty-courses-safely-60-min) |
| FR-ATT-01 | Admin picks a course and a date and marks each enrolled active student Present or Absent, then saves in one action | [M9](#m9-save-attendance-and-read-it-as-a-student-80-min) |
| FR-ATT-02 | Future dates are rejected | [M9](#m9-save-attendance-and-read-it-as-a-student-80-min) |
| FR-ATT-03 | Saving again for the same course and date updates the existing records (no duplicates) | [M9](#m9-save-attendance-and-read-it-as-a-student-80-min) |
| FR-ATT-04 | Attendance summary per student per course: classes held, present, percentage, flag if below 75% | [M7](#m7-complete-the-student-record-with-academic-history-105-min) |
| FR-MRK-01 | Admin picks a course and enters marks per student per assessment type | [M10](#m10-save-a-complete-assessment-and-publish-the-result-80-min) |
| FR-MRK-02 | Obtained marks must be between 0 and max marks | [M10](#m10-save-a-complete-assessment-and-publish-the-result-80-min) |
| FR-MRK-03 | System computes course percentage and letter grade | [M7](#m7-complete-the-student-record-with-academic-history-105-min) |
| FR-MRK-04 | Student sees their own marks and grades | [M10](#m10-save-a-complete-assessment-and-publish-the-result-80-min) |
| FR-PRT-03 | Student sees own attendance summary | [M9](#m9-save-attendance-and-read-it-as-a-student-80-min) |
| FR-PRT-04 | Student sees own marks and grades | [M10](#m10-save-a-complete-assessment-and-publish-the-result-80-min) |
| FR-DSH-03 | "Recently added students" (latest 5) | [M8](#m8-filter-the-directory-and-show-recent-additions-45-min) |

### Could (3)

| FR ID | Requirement | Check in |
|---|---|---|
| FR-STU-05 | Sort by name, roll number or semester | [M13](#m13-sort-and-export-the-filtered-directory-65-min) |
| FR-STU-09 | Export the current filtered list as CSV | [M13](#m13-sort-and-export-the-filtered-directory-65-min) |
| FR-DSH-02 | Students-per-department bars (plain CSS, no chart library) | [M14](#m14-compare-departments-on-the-dashboard-30-min) |

**Outside these 40 FRs** · Leave the teacher role, marks report export, printable report cards, dark mode, URL-synced search, migrations and deployment for a separate decision. Exclude messaging, email recovery, fees, timetables, hostel and library functions, uploads, real-time notifications and multi-college support. Use a single college and synthetic demo data.

## 3. Technical decisions

### Project layout and references

Treat `Student management system/` as the SMS project root. This plan and the [requirements](requirements.md), [workflow](ai-workflow-guide.md), [setup](setup-guide.md), [API](api-spec.md), [database](database-schema.md), [backend](backend-guidelines.md), [frontend](frontend-guidelines.md) and [testing](testing-and-acceptance.md) guides are together here. The following tree describes the **planned** submission layout. Keep links working if the guides move into `docs/` at submission.

```text
Student management system/
  plan.md   README.md   AGENTS.md   .gitignore
  docs/                         project guides and screenshots
  backend/
    run.py   seed.py   requirements.txt   .env.example
    app/                        factory, config and extensions
      models/   schemas/   services/   routes/   utils/
    tests/                      fixtures and feature tests
    instance/                   local sms.db, ignored
  frontend/
    index.html   package.json   vite.config.js   .env.example
    src/
      main.jsx   App.jsx
      api/   context/   hooks/   routes/   styles/   utils/
      components/ui/   components/layout/
      pages/admin/   pages/student/
```

### Application boundaries

| Area | Decision and verification |
|---|---|
| Local tools | Python 3.11+, Node.js 20+, Git and a REST client. Check installed versions against the setup guide and the chosen Vite tooling. Keep React 18 and React Router v6 as specified even if a scaffold supplies other majors. Use free tools throughout. |
| Server | Flask 3 application factory and blueprints. Thin routes validate bodies and queries with marshmallow and call one service. Services enforce rules, query via Flask-SQLAlchemy and commit once or roll back. Models define relationships and constraints. |
| Storage | SQLite at `backend/instance/sms.db`. Import models before `db.create_all()`. Enable foreign keys on every connection. Keep email lowercase and unique on `users`. A student has one unique user link. Departments own students and courses. |
| Data integrity | Enforce unique roll number, course code and student/course pair. Attendance and marks reference enrollments, unique by enrollment/date and enrollment/exam type. Deactivating preserves history. Only unenrolling cascades to those two child sets. Never store computed percentages or grades. |
| Client | Vite, React 18 with JavaScript and hooks, React Router DOM v6, one Axios client, ESLint and Prettier. Plain CSS with variables, Flexbox and Grid. No UI kit, Redux or chart library. Context holds auth and toasts. Pages own server data and call `api/` functions. UI components receive props. |
| Configuration | Load backend settings via python-dotenv. Keep local secrets out of version control. Commit placeholder `.env.example` files. Allow CORS only from `http://localhost:5173`. Expose only `VITE_API_URL=http://localhost:5000/api/v1` to the client. |

### API and access rules

All API paths below are relative to `/api/v1` unless written in full. Browser paths have no API prefix. Use `snake_case` JSON, `YYYY-MM-DD` dates and UTC ISO 8601 timestamps. Return `data` on success (200, 201 for creation). Paginated lists add `meta` with `page`, `per_page`, `total` and `pages`. Default to page 1 and 10 rows, cap at 50. Keep departments and course rosters unpaginated as specified.

| Caller | Allowed routes | Negative check |
|---|---|---|
| Public | `GET /health` and `POST /auth/login` | A protected request without a valid token returns 401. |
| Either signed-in role | `GET /auth/me`, `GET /departments` and, when included, `POST /auth/change-password` | Missing, invalid or expired tokens return 401. |
| Admin | Students, courses, enrollments, attendance, marks and dashboard | Student tokens return 403 on every admin group, even for the student's own ID. |
| Student | `/me/profile`, `/me/courses`, `/me/attendance`, `/me/marks` via GET | Admin tokens return 403. Derive the student from JWT identity. Never accept a target ID. |

- Issue a 60-minute Flask-JWT-Extended access token with the user ID as a string and a role claim. Send it as a Bearer token. Store it under `sms_token` in localStorage per the frontend guide. Restore the user with `/auth/me` before showing protected content. Never put tokens in logs or URLs or render raw HTML.
- Use Werkzeug password hashes. Never serialize a hash. The only plaintext credential returned is the generated `temp_password` on successful student creation. Keep that value out of storage, logs and screenshots.
- Return `error.code` and `error.message` consistently. Use 400 for malformed JSON or bad query parameters, 401 for authentication, 403 for role denial, 404 for missing resources, 409 for conflicts and 422 for invalid input. Include `error.details` for validation and field-specific 409s. Return JSON for 404/405 and a generic 500, logging unexpected exceptions only on the server.
- Mirror every applicable rule and exact message in [requirements §7](requirements.md) in controlled forms and server schemas. Allowlist writable fields. Reject attempts to set protected fields such as `role`, `id`, `is_active` or timestamps. Map field errors under labelled inputs, disable repeat submissions, confirm destructive actions and announce outcomes.

### How to run each slice

1. Read the listed FRs and matching API section. Ask for one small change at a time with its expected files and tests. Review the diff against both guides before running it.
2. Work from constraints and service rules to the route. Run pytest and try the API with a REST client before wiring React. Cover success, bad input, access denial and an edge case where applicable.
3. Connect the page. Check loading, empty, failure with retry and success, then verify the acceptance checks in a running browser. Tick a task only after observing the result.
4. Before each commit run `pytest -q`, check the console and run `npm run lint` for client changes. Commit small, explainable changes with FR IDs where applicable. Aim for 20+ meaningful commits across the build. Record progress and any scope change at the end of each session.

### Screens and navigation

The referenced `ui-ux-spec.md` was unavailable. Follow the frontend guide for the shell, breakpoints and tokens. Use the documented browser paths `/`, `/login`, `/dashboard`, `/students` and `/me`, with a catch-all for unknown paths. A wrong role returns to its own home. The remaining browser paths and arrangements below are **proposals**. The proposed browser routes add no API endpoints.

| Area | Proposed browser navigation and layout |
|---|---|
| Admin records | `/students/new`, `/students/:id`, `/students/:id/edit`. Link the directory to profile, courses and result sections. Share create and edit fields. |
| Course work | `/courses`, `/courses/new`, `/courses/:id`, `/courses/:id/edit`. Keep the picker and enrolled table together on the detail page. Use `/attendance` and `/marks` for course-based entry. |
| Student | Use `/me` for the profile, with `/me/courses`, `/me/attendance` and `/me/marks` for read-only views. |
| Either role | Link `/change-password` and Logout from the top bar. Show only destinations appropriate for that role. |

### Seed and calculation decisions

- Use `python seed.py` only on the disposable local database. It drops and recreates tables. Use a fixed random seed of 42, departments CSE, ISE, ECE, ME and CE, one demo admin, 30 students across semesters 1–6 including two inactive accounts, and 10 courses worth 2–4 credits. Keep one known active demo student and use only local demo credentials from [database schema §4](database-schema.md).
- **Agreed enrollment rule** · Assign each active student 3–5 distinct courses. Prefer exact department and semester matches and fill any shortage from other courses. This relaxes the schema guide's exact-match rule while preserving the counts. Verify 84–140 unique pairs across 28 active students and no new enrollments for inactive users.
- Seed about 12 weekday class dates over four weeks per enrollment, including low attendance cases. Seed `internal_1` for all and `internal_2` for about half, with varied scores. A new enrollment supplies the no-classes and no-marks cases.
- Count attendance rows per enrollment. Divide present by held and multiply by 100. With zero rows return `percentage: null` and `is_low: false`. Display one decimal and flag results below 75%.
- **Agreed marks rule** · Keep partially seeded results visible. Every save for `internal_1`, `internal_2`, `assignment` or `final` requires one score per active enrollee in that course. Blank is missing and 0 is a valid score. Enforce this on both sides and reject an incomplete batch before writing.
- Use `100 × sum(obtained) / sum(max)` for entered assessments only. No entries means null percentage and grade. Proposed boundary handling uses the unrounded ratio for grade and Low comparisons and rounds only for display.

| Minimum percentage | 90 | 80 | 70 | 60 | 50 | 40 | Below 40 |
|---|---:|---:|---:|---:|---:|---:|---:|
| Grade | O | A+ | A | B+ | B | C | F |
| Points | 10 | 9 | 8 | 7 | 6 | 5 | 0 |

## 4. Milestones

Follow M0–M7 for the Must features. M7 also covers the summary calculations needed for student detail. Finish M8–M12 and verify all Must and Should criteria before starting the Could features in M13–M14. Run M15 for any submission.

**File key** · Paths are relative to the planned tree. Server modules are under `backend/app/` and tests under `backend/tests/`. Client modules are under `frontend/src/`, with `admin/` and `student/` under `pages/`. Braces group related files. Include adjacent component CSS and register new routes in the factory or `App.jsx` as needed. Module names absent from the guides are proposed.

### M0. Connect React to Flask (50 min)

Prove the local app can read a public health response through the configured frontend origin.

**Expected files** · `.gitignore`, `backend/{run.py,requirements.txt,.env.example}`, `backend/app/{__init__,config,extensions}.py`, `routes/health_routes.py`, `utils/{errors,responses}.py`, `tests/{conftest,test_health}.py`, `frontend/{package.json,.env.example}`, `frontend/src/{main,App}.jsx`, `api/{client,health}.js`.

- [x] **15 min** · Check prerequisites and the project layout. Prepare the virtual environment and Vite client, record dependencies and ignore local secrets, the database, caches and build output.
- [x] **20 min** · Configure the factory, SQLite test configuration, CORS and JSON handlers. Test public `GET /health` and an unknown API path with pytest and a REST client.
- [x] **15 min** · Display the live health result from the shared client. Stop and restart Flask to prove the error and retry states. Keep the health test after the login page replaces the initial screen.

**Demo check** · With `python run.py` in `backend/` and `npm run dev` in `frontend/`, `http://localhost:5000/api/v1/health` returns `{"data":{"status":"ok"}}` and `http://localhost:5173` shows “API OK” without a CORS error. An unknown API path gives a JSON 404. Verify the initial project commit on GitHub as part of the planned setup.

### M1. Sign in and restore the right account (105 min)

Let an admin reach a protected home and a student open their own read-only profile after login or refresh.

**Expected files** · `models/{user,department,student}.py`, `backend/seed.py`, `schemas/{auth,student}_schema.py`, `services/{auth,student}_service.py`, `routes/{auth,me}_routes.py`, `utils/security.py`, `tests/{conftest,test_auth,test_authorization}.py`, `api/{auth,me,client}.js`, `context/{Auth,Toast}Context.jsx`, `routes/{ProtectedRoute,RoleRedirect}.jsx`, `App.jsx`, `pages/{LoginPage,NotFoundPage}.jsx`, `admin/DashboardPage.jsx`, `student/MyProfilePage.jsx`, `components/layout/` and `styles/`.

- [ ] **20 min** · Model users, departments and students with checks and indexes. Seed the five departments, admin and student accounts, including inactive cases. Test the user link and hash-only storage.
- [ ] **20 min** · Implement and probe `POST /auth/login` and `GET /auth/me`. Test normalized email, valid credentials, malformed input, mismatches, inactive accounts and expired tokens.
- [ ] **20 min** · Enforce backend roles and implement `GET /me/profile` from token identity. Test two different students, a missing token and an admin trying to read a student-only resource.
- [ ] **25 min** · Wire the login form, auth bootstrap, request and response interceptors, logout and accessible toasts. Keep login failures on the form. Handle protected 401s as expired sessions.
- [ ] **20 min** · Add guarded role homes, root redirect, navigation, catch-all and profile. Show the signed-in admin name until stats arrive. Check refresh, direct navigation and Back. Start FR-AUTH-04 here and complete the admin API and direct URL checks in M2–M3.

**Acceptance criteria from the requirements**

- **FR-AUTH-01:** Given valid credentials, when I submit the login form, then I land on `/dashboard` (admin) or `/me` (student). Given wrong email or wrong password, then I see the same message "Invalid email or password" (never reveal which part was wrong). The submit button is disabled while the request is running.
- **FR-AUTH-02:** Given I am logged in, when I refresh, then I stay logged in. Given my token expired, when I make any request, then I am sent to `/login` with the message "Session expired, please log in again".
- **FR-AUTH-03:** Given I click Logout, then the token is removed from storage and pressing Back does not show protected pages.
- **FR-AUTH-05:** Given an account with `is_active = false`, login fails with the standard invalid message and status `401`.

**Derived checks**

- **FR-PRT-01** · Compare the displayed profile with the signed-in student's seed row. There are no edit controls. Sign out and sign in as another student to rule out stale data.

### M2. Show real dashboard totals (75 min)

Give staff a dashboard whose four counts agree with the same seeded records used by the rest of the app.

**Expected files** · `models/{course,enrollment}.py`, `backend/seed.py`, `services/{department,dashboard}_service.py`, `routes/{department,dashboard}_routes.py`, `tests/{test_seed,test_dashboard,test_authorization}.py`, `api/{departments,dashboard}.js`, `admin/DashboardPage.jsx`, `components/ui/StatCard.jsx`.

- [ ] **20 min** · Define courses and enrollments with foreign keys, credit and semester checks and a unique student/course pair. Reject a duplicate pair in a database test.
- [ ] **20 min** · Seed courses and enrollments using the agreed selection rule. Run the disposable seed twice and compare counts, enrollment pairs and inactive exclusions.
- [ ] **20 min** · Serve `GET /departments` for either role and `GET /dashboard/stats` for admins. Verify the four counts, department breakdown and latest-five payload. Test 401, student 403 on stats and admin 200.
- [ ] **15 min** · Bind four stat cards to the response. Reload after a seed reset and test the failure and retry states. Verify the admin API denial from M1 with a real student token.

**Derived checks**

- **FR-DSH-01** · On a fresh seed expect 28 active students out of 30, 10 courses and 5 departments. Compare enrollments to the actual row count. The example value of 120 in the API guide is illustrative.

### M3. Find a student (60 min)

Let staff locate a student by name, roll number or login email without loading the entire directory.

**Expected files** · `schemas/student_schema.py`, `services/student_service.py`, `routes/student_routes.py`, `utils/pagination.py`, `tests/{test_students,test_authorization}.py`, `api/students.js`, `hooks/{useFetch,useDebounce}.js`, `admin/StudentsListPage.jsx`, `components/ui/{Table,Pagination,EmptyState,ErrorMessage,Spinner}.jsx`.

- [ ] **20 min** · Build admin-only `GET /students` with validated paging, a stable name order, bound case-insensitive search across four fields and an active-status query for the enrollment picker. Load user and department data efficiently.
- [ ] **20 min** · Probe the endpoint and test a 25-row fixture, mixed case, zero hits, a page past the end, invalid queries, missing token and wrong role. Confirm paging happens in the database.
- [ ] **20 min** · Connect search and pagination. Debounce for 300 ms, reset to page 1, cancel stale fetches and verify counts, end buttons, retry and the empty message. Test a student typing `/students` directly.

**Acceptance criteria from the requirements**

- **FR-AUTH-04:** Given I am a student, when I open `/students` by typing the URL, then I am redirected to `/me`. When I call an admin API with my token, then I get `403`. Given no token, protected APIs return `401`.
- **FR-STU-02:** Given 25 students, the list shows 10 per page with "Page 1 of 3", Previous/Next buttons (disabled at the ends) and the total count.
- **FR-STU-03:** Given I type "ana" in search, then after 300 ms of no typing the list shows matches on first name, last name, roll number or email containing "ana" (any case). Search resets to page 1. Zero matches shows an empty state: "No students match your search".

### M4. Register and maintain a student (110 min)

Let an admin create a usable login, correct personal details and suspend or restore access while retaining history.

**Expected files** · `schemas/student_schema.py`, `services/{student,auth}_service.py`, `routes/student_routes.py`, `utils/security.py`, `tests/{test_students,test_auth}.py`, `api/students.js`, `utils/validators.js`, `admin/{StudentFormPage,StudentDetailPage,StudentsListPage}.jsx`, `components/ui/{Input,Select,Modal,ConfirmDialog,Toast}.jsx`.

- [ ] **25 min** · Implement `POST /students` in one transaction. Check email across all users and unique roll numbers. Use `secrets.token_urlsafe(8)` with a letter and digit guarantee. Test 201, field-level 409/422, rollback and one-time disclosure.
- [ ] **20 min** · Add `GET` and `PUT /students/<id>`. Keep the roll number immutable, update the linked email and display name, and test duplicate email, prohibited fields and missing records.
- [ ] **20 min** · Add `DELETE /students/<id>` for deactivation and `POST /students/<id>/reactivate`. Test both status flags, blocked and restored login, history retention and the dashboard count.
- [ ] **25 min** · After REST checks, build the shared create/edit form with departments, matching validation and a copyable one-time password dialog. Sign in with the new account and verify the password never appears on a later read.
- [ ] **20 min** · Connect the profile section, edit and confirmed status actions. Recheck the list, detail, login and active count. Finish the academic sections in M7 before closing FR-STU-06.

**Acceptance criteria from the requirements**

- **FR-STU-01:** Given valid data, when I submit, then the student appears in the list, a login account exists with role `student`, and the response contains a one-time `temp_password` which the UI shows once in a copyable box with the warning "Shown only once". Given a duplicate roll number or email, I get a `409` and the form shows "Roll number already exists" / "Email already exists" next to the right field. Given invalid data, each bad field shows its own message (see validation rules, section 7).
- **FR-STU-07:** Roll number field is read-only on the edit form. Changing email updates the login email too. Saving shows a success toast.
- **FR-STU-08:** Given I click Deactivate, a confirm dialog appears ("Deactivate Asha Rao? She will no longer be able to log in."). After confirming, status becomes `inactive`, the student cannot log in, and their data remains. Reactivate reverses it.

### M5. Manage the course catalog (75 min)

Let staff find, create and edit a course and inspect its enrolled students.

**Expected files** · `schemas/course_schema.py`, `services/course_service.py`, `routes/course_routes.py`, `tests/test_courses.py`, `api/courses.js`, `admin/{CoursesListPage,CourseFormPage,CourseDetailPage}.jsx`, `utils/validators.js`.

- [ ] **20 min** · Add admin `GET /courses` with page, code/title search, department and semester filters. Serve `GET /courses/<id>` and `GET /courses/<id>/students` with enrollment IDs and linked student information.
- [ ] **20 min** · Implement `POST /courses` and `PUT /courses/<id>`. Test uniqueness, immutable code, valid departments, credits, semester, field limits, 404 and denial for students. Probe list and writes.
- [ ] **20 min** · Connect the paginated list and shared create/edit form. Try an invalid code, duplicate code, changed title and filtered search after saving.
- [ ] **15 min** · Display course data, count and linked roster. Compare an enrolled course and a new empty course. Open a student link and return.

**Acceptance criteria from the requirements**

- **FR-CRS-01:** Duplicate course code returns `409` and the form shows "Course code already exists".
- **FR-CRS-03:** Shows course info, enrollment count and a table of enrolled students (roll number, name, link to student).

**Derived checks**

- **FR-CRS-02** · Search separately by code and title, combine department and semester, then clear them. Match rows and pagination to the response.
- **FR-CRS-04** · Change title and credits, reload and confirm persistence. A direct update including a different code leaves the original intact.

### M6. Enroll a student and verify both views (75 min)

Enroll an active student from the course page and show the same course in that student's portal.

**Expected files** · `schemas/enrollment_schema.py`, `services/{enrollment,student}_service.py`, `routes/{enrollment,student,me}_routes.py`, `tests/{test_enrollments,test_authorization}.py`, `api/{enrollments,students,me}.js`, `admin/{CourseDetailPage,StudentDetailPage}.jsx`, `student/MyCoursesPage.jsx`.

- [ ] **20 min** · Validate `POST /enrollments` and enforce active membership, existence and uniqueness in the service and database. Test 201, missing student/course 404, duplicate 409 and inactive 422.
- [ ] **20 min** · Add `GET /students/<id>/courses` for admins and `GET /me/courses` for students. Probe both roles, denial for a student requesting any admin student route and isolation between two student accounts.
- [ ] **20 min** · Build a searchable, paged active-student picker. After enrollment refresh count and roster without reloading. Retry the same pair and verify no second row.
- [ ] **15 min** · Connect course lists on the admin student page and in the read-only portal. Confirm the new course appears under the correct login and an unenrolled account sees an empty state.

**Acceptance criteria from the requirements**

- **FR-ENR-01:** On the course detail page I pick a student (searchable dropdown or select) and click Enroll. The table updates without a full page reload.
- **FR-ENR-02:** Enrolling the same student twice returns `409` "Student is already enrolled in this course".
- **FR-ENR-03:** An inactive student returns `422` "Inactive students cannot be enrolled", and does not appear in the picker.
- **AC FR-PRT-05:** Student A requests `/api/v1/students/<B's id>` and gets `403`. The portal uses `/api/v1/me/...` endpoints only, which derive the student from the token, never from a client-supplied id.

**Derived checks**

- **FR-PRT-02** · Compare the signed-in student's course codes with that student's enrollment rows. Switch accounts and confirm the list changes. Repeat the isolation test for both results pages in M9 and M10.

### M7. Complete the student record with academic history (105 min)

Show staff a student's full record from seeded data, including real percentages and grades before building the entry screens.

**Expected files** · `models/{attendance,mark}.py`, `backend/seed.py`, `services/{attendance,mark}_service.py`, `routes/student_routes.py`, `tests/{test_students,test_attendance,test_marks,test_seed}.py`, `api/students.js`, `admin/StudentDetailPage.jsx`, `utils/formatters.js`.

- [ ] **20 min** · Model both child tables, enforce allowed status, assessment type, score bounds and unique keys, and test foreign keys and enrollment cascades.
- [ ] **20 min** · Complete the four-week attendance and varied marks seed. Repeat the reset and verify deterministic pairs, low attendance examples, partial assessment histories and grade variety.
- [ ] **20 min** · Compute attendance from each enrollment's rows. Add `GET /students/<id>/attendance-summary`. Test no classes, 74%, exactly 75% and a recurring decimal.
- [ ] **25 min** · Compute results over entered scores only. Add `GET /students/<id>/marks` with assessment slots, percentage, grade and points. Test every grade boundary, mixed maxima, zero and no marks. Probe both endpoints as admin and student.
- [ ] **20 min** · Complete the staff detail page with both summaries and accessible badges. Compare a seeded student, a new enrollment with no activity and a student with no courses.

**Acceptance criteria from the requirements**

- **FR-STU-06:** Detail page shows personal info, department, semester, status badge, enrolled courses, per-course attendance % and marks (empty states if none).
- **FR-ATT-04:** Percentage = present / classes held x 100, rounded to 1 decimal. Below 75% is shown with a red "Low" badge. A course with no classes held shows "No classes yet", never `NaN` or division by zero.

**Derived checks**

- **FR-MRK-03** · With 21/25 and 39/75, totals are 60/100, so the result is 60%, B+ and 7 points. No entries yield null percentage and grade, displayed as “-”. A recorded 0/25 yields 0% and F.

### M8. Filter the directory and show recent additions (45 min)

Let staff narrow a search and open one of the five newest records from the dashboard.

**Expected files** · `schemas/student_schema.py`, `services/{student,dashboard}_service.py`, `tests/{test_students,test_dashboard}.py`, `api/{students,dashboard}.js`, `admin/{StudentsListPage,DashboardPage}.jsx`.

- [ ] **15 min** · Finish and test `department_id`, `semester` and `status` filters on `GET /students`. Combine with `q` before counting and paging. Probe invalid and conflicting values.
- [ ] **15 min** · Add the three controls and Clear filters. Verify every change resets the page, a zero-result combination is recoverable and clearing restores the full list.
- [ ] **15 min** · Verify `recent_students` in the stats payload, then show the latest five on the dashboard. Create a sixth student, reload and compare ordering and links.

**Acceptance criteria from the requirements**

- **FR-STU-04:** Filters combine with search (AND). A "Clear filters" button resets everything.

**Derived checks**

- **FR-DSH-03** · The five newest records appear in descending creation order. Use ID as a proposed tie-breaker. With fewer than five rows, display only those available.

### M9. Save attendance and read it as a student (80 min)

Let staff mark a whole class once and let each student see the updated summary.

**Expected files** · `schemas/attendance_schema.py`, `services/attendance_service.py`, `routes/{attendance,me}_routes.py`, `tests/{test_attendance,test_authorization}.py`, `api/{attendance,me}.js`, `admin/AttendancePage.jsx`, `student/MyAttendancePage.jsx`.

- [ ] **20 min** · Serve `GET /attendance?course_id=…&date=…` for active enrollees only, with saved statuses or null. Add `GET /me/attendance` using M7's summary and JWT ownership.
- [ ] **25 min** · Validate `PUT /attendance` and upsert the whole course/date in one transaction. Probe repeated saves, invalid status, future date and an inactive or unrelated student. Test that a bad row leaves every row unchanged.
- [ ] **20 min** · Build the course/date picker, Present default for unsaved entries, bulk shortcuts and single Save. Reopen a saved date, change one entry and compare counts.
- [ ] **15 min** · Show the portal summary. Compare admin and student totals and the Low threshold. Confirm a second login cannot read the first student's results.

**Acceptance criteria from the requirements**

- **FR-ATT-01:** All students default to Present. A "Mark all present / absent" shortcut exists. Reopening the same course and date shows the previously saved values.
- **FR-ATT-02:** The date input's `max` is today, and the API returns `422` for a future date.

**Derived checks**

- **FR-ATT-03** · Save Present and then Absent for the same enrollment and date. Reopening shows Absent. Classes held stays constant and present falls by one.
- **FR-PRT-03** · The student's course, held, present, percentage and Low state match their staff detail view, including “No classes yet” for a new enrollment.

### M10. Save a complete assessment and publish the result (80 min)

Let staff enter valid scores for every active enrollee and let students read their own updated grades.

**Expected files** · `schemas/mark_schema.py`, `services/mark_service.py`, `routes/{mark,me}_routes.py`, `tests/{test_marks,test_authorization}.py`, `api/{marks,me}.js`, `admin/MarksPage.jsx`, `student/MyMarksPage.jsx`, `utils/{constants,validators}.js`.

- [ ] **20 min** · Serve `GET /marks?course_id=…` for active enrollees and `GET /me/marks` from the token. Verify four assessment slots, including nulls, and reuse M7's calculation.
- [ ] **25 min** · Validate `PUT /marks` for one course and assessment. Require exactly one score per active enrollee. Test missing, repeated, inactive and foreign IDs, invalid type, bounds, decimals, rollback and an update without duplicates.
- [ ] **20 min** · Connect the assessment grid. Show saved values, preserve zero, block missing scores and link `records.<index>.obtained_marks` errors to the right row. Recheck the saved roster after reload.
- [ ] **15 min** · Render the student's results and compare a hand calculation, an ungraded course and a second login with the corresponding staff views.

**Derived checks**

- **FR-MRK-01** · Save and reopen each assessment type. Resaving changes just that assessment. A partially populated seed remains readable. Completing all active rows is required for a new save.
- **FR-MRK-02** · Accept 0, 18.5 and 25 for a maximum of 25. Reject blanks, negative scores, 26 and maxima outside integer 1–100. Invalid bulk input returns 422 and persists no changes.
- **FR-MRK-04 / FR-PRT-04** · The signed-in student sees only their own scores, maximums, percentage, grade and grade points. Unentered assessments display “-”.

### M11. Change the signed-in user's password (40 min)

Allow both roles to replace their own password after verifying the current one.

**Expected files** · `schemas/auth_schema.py`, `services/auth_service.py`, `routes/auth_routes.py`, `tests/test_auth.py`, `api/auth.js`, `components/layout/Topbar.jsx`, `pages/ChangePasswordPage.jsx`, `utils/validators.js`.

- [ ] **20 min** · Implement and test `POST /auth/change-password` for the JWT user. Probe a wrong current password, a weak replacement, a missing token and a valid hash change for each role.
- [ ] **20 min** · Add a controlled form with current and new password fields. Require 8+ characters with a letter and a number. Verify errors, success notice and login with the replacement after logout.

**Acceptance criteria from the requirements**

- **FR-AUTH-06:** Given the correct current password and a valid new password (see section 7), the password changes and old password stops working. A wrong current password returns an error on the field `current_password`.

### M12. Remove enrollments and empty courses safely (60 min)

Let staff remove a selected enrollment and delete a course only after all enrollments are gone.

**Expected files** · `services/{enrollment,course}_service.py`, `routes/{enrollment,course}_routes.py`, `tests/{test_enrollments,test_courses}.py`, `api/{enrollments,courses}.js`, `admin/CourseDetailPage.jsx`, `components/ui/ConfirmDialog.jsx`.

- [ ] **20 min** · Implement `DELETE /enrollments/<id>` using the enrollment ID from the roster. Test cascade removal of just that pair's attendance and marks and preservation of all other records.
- [ ] **20 min** · Implement `DELETE /courses/<id>` with an existence check for any enrollment, including retained history for inactive students. Probe blocked and empty cases and wrong-role access.
- [ ] **20 min** · Add accessible confirmations and toasts. Exercise Cancel and Confirm on disposable data. Refresh the roster, student portal and stats, then verify that the course can be removed only when empty.

**Acceptance criteria from the requirements**

- **FR-CRS-05:** Given a course with enrollments, delete returns `409` with message "Cannot delete a course that has enrolled students". The UI shows this message in a toast. Given a course without enrollments, a confirm dialog then deletes it.
- **FR-ENR-04:** The confirm dialog states clearly that attendance and marks for this course will be deleted.

### M13. Sort and export the filtered directory (65 min)

Give an admin a CSV containing every matching student in the same order as the filtered directory.

**Expected files** · `schemas/student_schema.py`, `services/student_service.py`, `tests/test_students.py`, `api/students.js`, `admin/StudentsListPage.jsx`, `utils/csv.js`.

- [ ] **15 min** · Allowlist `name`, `roll_number` and `semester` with the optional descending `-` prefix on `GET /students`. Apply a stable ID tie-breaker before paging. Probe both orders, tied rows and invalid keys.
- [ ] **15 min** · Wire accessible sort controls. Reset to page 1 and keep search and filters when the order changes. Verify page boundaries with repeated names.
- [ ] **20 min** · On Export only, capture the current query, filters and sort. Start at page 1 and fetch one page at a time, up to 50 rows, through `meta.pages`. Build a browser CSV from the visible data columns. Quote special characters and handle spreadsheet formula prefixes as text.
- [ ] **15 min** · Check the file against a 53-match fixture starting on page 2. Test empty results, quotes, commas and a failed second request. Avoid a partial download or duplicate clicks.

**Derived checks**

- **FR-STU-05** · Each supported ascending and descending order matches the API across pages. Default order is by name.
- **FR-STU-09** · Expect one header and 53 distinct matching records in order, excluding nonmatches, action controls and credentials. Normal browsing fetches only the requested page. No new endpoint is needed.

### M14. Compare departments on the dashboard (30 min)

Show how the active student population is distributed across departments.

**Expected files** · `services/dashboard_service.py`, `tests/test_dashboard.py`, `api/dashboard.js`, `admin/DashboardPage.jsx`, `components/ui/DepartmentBars.{jsx,css}`.

- [ ] **15 min** · Verify the existing `students_by_department` aggregation against deactivation, an empty department and zero active students. Confirm it matches `total_students` and remains admin-only.
- [ ] **15 min** · Render plain CSS bars with department labels and numeric counts. Check narrow layouts, equal counts, zero counts and the all-zero case.

**Derived checks**

- **FR-DSH-02** · Every department appears with its exact count. Bar lengths are proportional, all-zero data renders safely and the labels alone convey the values.

### M15. Verify the release and rehearse the demo (120 min)

Prove a second person can set up the project, run the checks and follow the five-minute demo.

**Expected files** · `backend/tests/`, `backend/seed.py`, `frontend/src/` for verified fixes, `README.md`, screenshots, `docs/`, project `AGENTS.md` and `plan.md`.

- [ ] **20 min** · On a clean local setup, follow the README draft, reseed disposable data, run `pytest -q` and check that all required scenarios below are covered. Restore the demo seed after isolated tests.
- [ ] **20 min** · Measure student and course list requests with a separate 1,000-student dataset. Inspect pagination, eager loading and query counts. Record elapsed times and investigate any response at or above 500 ms.
- [ ] **25 min** · Run the full 37-item manual checklist on seeded data. Repeat the main paths in current Chrome, Edge and Firefox. Stop the API for error states, restart and retry. Record failures and retest fixes.
- [ ] **20 min** · Check keyboard-only login and registration, modal focus, labels, contrast and narrow layouts. Run `npm run lint` and `npm run build`. Resolve console errors or warnings and rerun affected tests.
- [ ] **20 min** · Finish setup and reset instructions, run/test commands, feature list, stack, tree, local demo credentials, 4+ screenshots, limitations and next steps. Review ignored files, project instructions, plan log and meaningful commit history.
- [ ] **15 min** · Reset demo data, rehearse the timed sequence below and record actual duration. Verify that each completed FR has evidence and identify one real AI mistake found during review, if any.

**Demo check** · A fresh run passes the release checks below. A second person can follow the README. Record any untested, failed or deferred item explicitly before describing the result as complete.

## 5. Verification and demo

### Evidence required for completion

| Check | Evidence to collect during the build |
|---|---|
| Backend | At least 15 independent, passing pytest tests covering every scenario in [backend §13](backend-guidelines.md). Use a fresh in-memory SQLite database, Flask client, admin and student tokens and a student factory. Name tests by behavior, condition and expected outcome. Reference FR IDs in tests. |
| Access and validation | Test successful, wrong-password and inactive login, missing/expired token, wrong role, student A requesting B, valid creation, email and roll conflicts, invalid fields, pagination/search and deactivation blocking login. Include invalid phone, future DOB, semester 9 and attempted protected-field writes. |
| Course and results | Test duplicate course codes, blocked deletion, duplicate and inactive enrollment, scoped cascade deletion, attendance upsert and future rejection, marks bounds, roster completeness and atomic rollback. Test percentages, grade boundaries and no-mark results separately. |
| Manual | Use [testing §2](testing-and-acceptance.md) as the 37-item checklist. Record pass, fail or deferred alongside the relevant FR and retest after fixes. Also verify sorting, full CSV export, department bars and password changes. |
| Responsive and accessible | Check 360, 768, 1024, 1280 and 1440 px. Collapse navigation on phones and scroll wide tables within their containers. Verify semantic headings, captions, labelled controls, field error links, visible focus, keyboard-only actions, modal focus trap/Escape/return, live toasts, text badges and at least 4.5:1 text contrast. Respect reduced motion. |
| Maintainability | Review for PEP 8, short documented services, no queries in routes, no request objects in services, one component per file, adjacent CSS, cleaned-up effects and no dead code. Split components near 150 lines and source files near 250. Confirm imports and approved packages. |
| Handoff | Verify a runnable README, example environment files, one-command seed, screenshots without private data, passing test/lint/build output and a reviewable project history. Keep secrets, local databases, virtual environments, dependencies and build artifacts out of Git. Check the intended GitHub submission contains the documented files. |

### Five-minute rehearsal

| Time | Action and expected result |
|---|---|
| 0:00 | Pitch the office problem and trace React → Flask → SQLite. |
| 0:30 | Sign in as admin and explain why the active count is 28. |
| 1:00 | Search, filter and paginate. Trigger invalid and duplicate input. Create a new student and keep the one-time credential available privately for the student login. |
| 2:00 | Enroll that student from a course page, then show the duplicate rejection. |
| 2:30 | Save attendance and one complete assessment. Use a small seeded roster with most scores already present so the new student's score can be entered in time. |
| 3:15 | Sign in as the new student. Show the course, attendance and grade. Type `/students` and verify the redirect to `/me`. |
| 3:45 | Trace one route, its service and a test. Point out validation and the role check. |
| 4:30 | Show the plan, commit history and a genuine review finding. Explain how it was detected and verified. |
| 5:00 | Take questions on ownership, hashing, service boundaries, concurrent saves and possible future teacher access. |

## 6. Risks and open points

| Risk or gap | How to handle it |
|---|---|
| The full scope exceeds the original lab window | Re-estimate after M3 and M7 using actual time. Follow the cut order in §2 if a deadline is fixed. Keep working features and record exactly which demo steps remain. |
| Missing UI specification and project instructions file | Use the labelled screen proposals and the supplied frontend guide. Check any later `ui-ux-spec.md` or project `AGENTS.md` before claiming compliance with it. |
| An expired session looks like a failed login | Keep login 401 handling separate from protected requests. Test a direct protected URL, reload, logout, removed token and expired token. Keep the UI hidden while restoring identity. |
| Inactive accounts have historical records | Keep status and login activation synchronized in one transaction. Filter entry rosters and the enrollment picker to active students. Count retained enrollments when guarding course deletion. |
| A reset or failed batch destroys data | Confirm the disposable target before seeding. Use an isolated test database. Verify rollback with one bad row in a valid batch and check unrelated enrollments after a cascade. |
| Two admins save the same roster | The API specifies upserts and no version field. Test sequential repeated saves and document the observed outcome. Do not promise conflict detection. |
| Export spans pages that may change | Freeze the query and use deterministic ordering. Detect duplicate IDs or a changed total and prompt a retry. The paginated API cannot guarantee a point-in-time snapshot. |
| “Today” near midnight | For the local demo, use the same machine-local calendar date on the client and server for attendance. Verify yesterday, today and tomorrow around midnight. The guides specify UTC timestamps but leave the college time zone open. |

## 7. Progress log

### 19 December 2026 · Implementation and automated checks

Implemented the student and course records, login and portal UI, enrollments, attendance, marks, dashboard and seed script. Added backend coverage for role access, record validation, enrollment, attendance, grades and cascade deletion. Twenty-five pytest cases passed; frontend lint and the production build passed. An isolated seeded API returned 28 active students, 10 courses, 110 enrollments and five departments; the frontend server returned HTTP 200.

Browser automation was unavailable, so the manual checklist, responsive and accessibility checks, screenshots and demo rehearsal are not yet verified. React Router 6 has npm audit findings whose available fix is v7, contrary to the plan's required major version. The service-layer and client-validation requirements, broader acceptance tests, and a full maintainability review also remain open. Do not mark milestones complete until their running-app checks pass.

### 19 December 2026 · Authentication work in progress

Added a user model and API routes for login, session restoration and password changes. Added tests for authentication and inactive users. The student model and its profile, the login UI, seed data, role-protected application routes and all remaining milestones are still outstanding. Do not treat M1 as complete.

### 18 December 2026 · M0

**Done** — Flask health and JSON error responses, restricted CORS and the React connection page are running. Three backend tests, frontend lint and build passed. Chrome showed the error state and a successful retry after restarting Flask.

**Open** — React Router v6 has reported security advisories and is deferred until M1. Vite 6.4.6 passed npm audit at installation.

**Next** — Start M1 and resolve the router version in light of the required v6 constraint and its advisories.

### 18 December 2026 · Planning

**Done** — Reviewed all eight guides, mapped all 40 FRs and recorded decisions on scope, location, seed data, screens, CSV and assessment completeness.<br>
**Open** — The UI reference is unavailable. Screen proposals are marked. No application code, setup, seed, tests or demo have been run for this plan.<br>
**Next** — When implementation begins, start with M0 and record the health response and browser result.

At each session end add the date and two or three lines covering completed FRs with evidence, blockers or changes, and the next unchecked task.
