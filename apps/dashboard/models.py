from django.conf import settings
from django.db import models


class Notice(models.Model):
    """Campus placement announcements published by TPO Admin."""

    class TargetRole(models.TextChoices):
        ALL = "ALL", "Everyone"
        STUDENT = "STUDENT", "Students Only"
        COMPANY = "COMPANY", "Companies Only"

    created_by = models.ForeignKey(
        settings.AUTH_USER_MODEL,
        on_delete=models.CASCADE,
        related_name="notices",
    )
    title = models.CharField(max_length=200)
    content = models.TextField()
    target_role = models.CharField(
        max_length=20,
        choices=TargetRole.choices,
        default=TargetRole.ALL,
    )
    created_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-created_at"]

    def __str__(self) -> str:
        return self.title
