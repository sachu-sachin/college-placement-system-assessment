from django.conf import settings
from django.core.validators import MaxValueValidator, MinValueValidator
from django.db import models

BRANCH_CHOICES = [
    ("CSE", "Computer Science & Engineering"),
    ("IT", "Information Technology"),
    ("ECE", "Electronics & Communication"),
    ("EEE", "Electrical & Electronics"),
    ("MECH", "Mechanical Engineering"),
    ("CIVIL", "Civil Engineering"),
    ("AI_DS", "AI & Data Science"),
]


class StudentProfile(models.Model):
    """Academic and placement profile for a student user."""

    user = models.OneToOneField(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="student_profile",
    )
    roll_number = models.CharField(max_length=30, unique=True)
    branch = models.CharField(max_length=20, choices=BRANCH_CHOICES)
    cgpa = models.DecimalField(
        max_digits=4,
        decimal_places=2,
        validators=[MinValueValidator(0.0), MaxValueValidator(10.0)],
    )
    active_backlogs = models.PositiveIntegerField(default=0)
    graduation_year = models.PositiveIntegerField(default=2027)
    phone = models.CharField(max_length=20, blank=True)
    skills = models.TextField(blank=True, help_text="Comma-separated skills")
    resume = models.FileField(upload_to="resumes/", blank=True, null=True)
    is_placed = models.BooleanField(default=False)
    is_verified = models.BooleanField(default=True)
    updated_at = models.DateTimeField(auto_now=True)

    @property
    def skills_list(self) -> list[str]:
        return [s.strip() for s in self.skills.split(",") if s.strip()]

    def __str__(self) -> str:
        return f"{self.roll_number} - {self.user.get_full_name() or self.user.username}"
