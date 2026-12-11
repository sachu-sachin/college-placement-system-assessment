from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models
from django.utils import timezone

from apps.companies.models import CompanyProfile
from apps.students.models import StudentProfile


class JobDrive(models.Model):
    """Campus recruitment drive posted by an approved company."""

    class Status(models.TextChoices):
        OPEN = "OPEN", "Open"
        CLOSED = "CLOSED", "Closed"

    company = models.ForeignKey(
        CompanyProfile,
        on_delete=models.CASCADE,
        related_name="job_drives",
    )
    title = models.CharField(max_length=150)
    description = models.TextField()
    package_lpa = models.DecimalField(
        max_digits=6,
        decimal_places=2,
        validators=[MinValueValidator(0.0)],
    )
    location = models.CharField(max_length=120)
    min_cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        default=6.00,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
    )
    allowed_branches = models.CharField(
        max_length=200,
        default="ALL",
        help_text="Comma-separated branch codes (e.g. CSE,IT,ECE) or ALL",
    )
    max_backlogs = models.PositiveIntegerField(default=0)
    deadline = models.DateField()
    status = models.CharField(
        max_length=10,
        choices=Status.choices,
        default=Status.OPEN,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    @property
    def is_accepting_applications(self) -> bool:
        return self.status == self.Status.OPEN and self.deadline >= timezone.localdate()

    @property
    def allowed_branch_list(self) -> list[str]:
        return [b.strip().upper() for b in self.allowed_branches.split(",") if b.strip()]

    def check_eligibility(self, student: StudentProfile) -> tuple[bool, list[str]]:
        """Return (is_eligible, reasons) for a given student profile."""
        reasons: list[str] = []

        if self.status != self.Status.OPEN:
            reasons.append("Drive is closed.")
        elif self.deadline < timezone.localdate():
            reasons.append("Application deadline has passed.")

        if not student.is_verified:
            reasons.append("Student profile is not verified by TPO.")

        if getattr(settings, "SINGLE_OFFER_POLICY", True) and student.is_placed:
            reasons.append("Already placed under single-offer policy.")

        if student.cgpa <= self.min_cgpa:
            reasons.append(f"Minimum CGPA required is {self.min_cgpa} (yours: {student.cgpa}).")

        if student.active_backlogs > self.max_backlogs:
            reasons.append(
                f"Maximum allowed backlogs is {self.max_backlogs} (yours: {student.active_backlogs})."
            )

        branches = self.allowed_branch_list
        if "ALL" not in branches and student.branch.upper() not in branches:
            reasons.append(f"Branch {student.branch} is not in allowed branches ({self.allowed_branches}).")

        if not student.resume:
            reasons.append("Please upload your resume before applying.")

        return (len(reasons) == 0, reasons)

    def __str__(self) -> str:
        return f"{self.title} - {self.company.company_name}"


class Application(models.Model):
    """Student application to a specific job drive."""

    class Status(models.TextChoices):
        APPLIED = "APPLIED", "Applied"
        SHORTLISTED = "SHORTLISTED", "Shortlisted"
        REJECTED = "REJECTED", "Rejected"
        SELECTED = "SELECTED", "Selected"

    student = models.ForeignKey(
        StudentProfile,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    job_drive = models.ForeignKey(
        JobDrive,
        on_delete=models.CASCADE,
        related_name="applications",
    )
    status = models.CharField(
        max_length=20,
        choices=Status.choices,
        default=Status.APPLIED,
    )
    applied_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        unique_together = ("student", "job_drive")
        ordering = ["-applied_at"]

    def __str__(self) -> str:
        return f"{self.student.roll_number} -> {self.job_drive.title} ({self.status})"


class InterviewRound(models.Model):
    """Tracks individual interview rounds for an application."""

    class Result(models.TextChoices):
        PENDING = "PENDING", "Pending"
        PASSED = "PASSED", "Passed"
        FAILED = "FAILED", "Failed"

    application = models.ForeignKey(
        Application,
        on_delete=models.CASCADE,
        related_name="rounds",
    )
    round_name = models.CharField(max_length=100)
    scheduled_at = models.DateTimeField()
    result = models.CharField(
        max_length=15,
        choices=Result.choices,
        default=Result.PENDING,
    )
    remarks = models.TextField(blank=True)
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["scheduled_at"]

    def __str__(self) -> str:
        return f"{self.application} - {self.round_name} ({self.result})"
