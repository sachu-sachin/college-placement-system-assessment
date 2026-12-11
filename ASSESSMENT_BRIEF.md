# Django Fullstack Debugging Assessment — Student Brief

## Objective
You are given a **College Placement System** built with **HTML, CSS, JavaScript, Python Django, and MySQL/SQLite**. The codebase contains several bugs across configuration, URLs, frontend, database/ORM, and backend views/forms/security.

Your task is to **identify, fix, and document** all issues so that every workflow below works end-to-end and all automated tests pass.

---

## Setup & Commands
1. Activate the virtual environment:
   ```powershell
   .\.venv\Scripts\Activate.ps1
   ```
2. Run Django checks, start the server, and run tests:
   ```powershell
   python manage.py check
   python manage.py runserver
   python manage.py test apps
   ```

## Demo Accounts
| Role | Username | Password |
| :--- | :--- | :--- |
| **TPO Admin** | `admin` | `Admin@123` |
| **Company / Recruiter** | `acme_hr` | `Company@123` |
| **Student** | `student1` | `Student@123` |

---

## Expected-Behavior Checklist

### 1. Startup, Styling & Navigation
- [ ] `python manage.py check` and `python manage.py runserver` start cleanly without system errors.
- [ ] All pages load with proper CSS styling and interactive JavaScript behavior.
- [ ] Live search on the **Job Drives** page filters drive cards as you type.

### 2. Student Workflow
- [ ] A student can update their profile and upload a `.pdf` resume (under 5 MB), and the uploaded resume persists and can be viewed.
- [ ] Eligibility checks accurately allow students whose CGPA is **greater than or equal to** the drive's minimum CGPA.
- [ ] Viewing a drive detail page and clicking **Apply Now** submits the application cleanly.
- [ ] Attempting to apply to the same drive twice is handled gracefully without a server error.

### 3. Company & Security Workflow
- [ ] A company can view applicants **only for its own** job drives and must be blocked from viewing another company's applicants.
- [ ] Marking an applicant as `SELECTED` updates the student's placement status in the database so that single-offer policy and placement counts reflect it immediately.

### 4. TPO Admin Workflow & Tests
- [ ] The TPO Admin dashboard displays accurate placed-student counts and the **Branch-wise Placement Summary** table.
- [ ] `python manage.py test apps` passes completely with 0 failures and 0 errors.

---

## What to Submit
For each bug you fix, submit a short note containing:
1. **Symptom** (what went wrong)
2. **Root Cause** (file, symbol, and why it failed)
3. **Fix** (what you changed and how you verified it)
