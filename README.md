# College Placement System Using Python

A full-stack campus recruitment portal built with **HTML, CSS, JavaScript**, **Python Django**, and **MySQL**.

## Features
- **Role-Based Access**: Student, Company/Recruiter, and TPO Admin roles.
- **Student Portal**: Academic profile, PDF resume upload, live job search & eligibility badges, one-click apply, and interview round tracking.
- **Recruiter Portal**: Post & manage job drives, filter applicants, download resumes, schedule interview rounds, and issue offers.
- **TPO Admin Portal**: Approve/revoke companies, verify students, publish campus notices, view branch-wise placement analytics, and export placed-student CSV reports.

## Setup Instructions

1. **Activate virtual environment & install dependencies**
   ```powershell
   .\.venv\Scripts\Activate.ps1
   pip install -r requirements.txt
   ```

2. **Configure MySQL**
   - Ensure the `MySQL80` service is running.
   - Create the database in MySQL:
     ```sql
     CREATE DATABASE college_placement_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
     ```
   - Update `.env` (see `.env.example`) with `DB_ENGINE=mysql`, `DB_NAME=college_placement_db`, `DB_USER`, and `DB_PASSWORD`.

3. **Run migrations & create a TPO Admin user**
   ```powershell
   python manage.py migrate
   python manage.py createsuperuser
   ```

4. **Start the development server**
   ```powershell
   python manage.py runserver
   ```
   Open `http://127.0.0.1:8000/` in your browser.
