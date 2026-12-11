from datetime import timedelta
from decimal import Decimal

from django.core.files.uploadedfile import SimpleUploadedFile
from django.test import TestCase
from django.urls import reverse
from django.utils import timezone

from apps.accounts.models import User
from apps.companies.models import CompanyProfile
from apps.jobs.models import Application, InterviewRound, JobDrive
from apps.students.models import StudentProfile


class PlacementWorkflowTests(TestCase):
    def setUp(self):
        self.admin_user = User.objects.create_user(
            username="tpoadmin",
            email="tpo@college.edu",
            password="Password123!",
            role=User.Role.ADMIN,
        )
        self.company_user = User.objects.create_user(
            username="acme_hr",
            email="hr@acme.com",
            password="Password123!",
            role=User.Role.COMPANY,
        )
        self.company = CompanyProfile.objects.create(
            user=self.company_user,
            company_name="Acme Tech",
            hr_name="Jane Doe",
            is_approved=True,
        )
        self.student_user = User.objects.create_user(
            username="stu1",
            email="stu1@college.edu",
            password="Password123!",
            role=User.Role.STUDENT,
        )
        self.student = StudentProfile.objects.create(
            user=self.student_user,
            roll_number="CS2027001",
            branch="CSE",
            cgpa=Decimal("8.50"),
            active_backlogs=0,
            resume=SimpleUploadedFile("resume.pdf", b"%PDF-1.4 test", content_type="application/pdf"),
        )
        self.drive = JobDrive.objects.create(
            company=self.company,
            title="Software Engineer",
            description="Backend Django role",
            package_lpa=Decimal("12.00"),
            location="Bengaluru",
            min_cgpa=Decimal("7.50"),
            allowed_branches="CSE,IT",
            max_backlogs=0,
            deadline=timezone.localdate() + timedelta(days=10),
        )

    def test_eligibility_checks(self):
        eligible, reasons = self.drive.check_eligibility(self.student)
        self.assertTrue(eligible)
        self.assertEqual(reasons, [])

        self.student.cgpa = Decimal("6.90")
        eligible, reasons = self.drive.check_eligibility(self.student)
        self.assertFalse(eligible)
        self.assertTrue(any("CGPA" in r for r in reasons))

    def test_student_cannot_access_company_create_drive(self):
        self.client.force_login(self.student_user)
        resp = self.client.get(reverse("jobs:drive_create"))
        self.assertEqual(resp.status_code, 302)

    def test_end_to_end_apply_shortlist_select_and_csv(self):
        # Student applies
        self.client.force_login(self.student_user)
        resp = self.client.post(reverse("jobs:apply", args=[self.drive.pk]))
        self.assertEqual(resp.status_code, 302)
        app = Application.objects.get(student=self.student, job_drive=self.drive)
        self.assertEqual(app.status, Application.Status.APPLIED)

        # Duplicate apply prevented
        self.client.post(reverse("jobs:apply", args=[self.drive.pk]))
        self.assertEqual(Application.objects.filter(student=self.student, job_drive=self.drive).count(), 1)

        # Company schedules round and marks SELECTED
        self.client.force_login(self.company_user)
        InterviewRound.objects.create(
            application=app,
            round_name="Technical Round 1",
            scheduled_at=timezone.now() + timedelta(days=2),
        )
        resp = self.client.post(
            reverse("jobs:update_status", args=[app.pk]),
            {"status": Application.Status.SELECTED},
        )
        self.assertEqual(resp.status_code, 302)
        self.student.refresh_from_db()
        self.assertTrue(self.student.is_placed)

        # Single-offer policy blocks applying to another drive
        drive2 = JobDrive.objects.create(
            company=self.company,
            title="Data Analyst",
            description="Analytics role",
            package_lpa=Decimal("10.00"),
            location="Pune",
            min_cgpa=Decimal("7.00"),
            allowed_branches="ALL",
            max_backlogs=0,
            deadline=timezone.localdate() + timedelta(days=10),
        )
        eligible, reasons = drive2.check_eligibility(self.student)
        self.assertFalse(eligible)
        self.assertTrue(any("single-offer" in r for r in reasons))

        # Admin exports CSV
        self.client.force_login(self.admin_user)
        csv_resp = self.client.get(reverse("dashboard:export_placements"))
        self.assertEqual(csv_resp.status_code, 200)
        self.assertIn("CS2027001", csv_resp.content.decode())
