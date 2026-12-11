from django import forms
from django.utils import timezone

from .models import InterviewRound, JobDrive


class JobDriveForm(forms.ModelForm):
    class Meta:
        model = JobDrive
        fields = (
            "title",
            "description",
            "package_lpa",
            "location",
            "min_cgpa",
            "allowed_branches",
            "max_backlogs",
            "deadline",
            "status",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
            "deadline": forms.DateInput(attrs={"type": "date"}),
            "allowed_branches": forms.TextInput(
                attrs={"placeholder": "ALL or comma-separated: CSE,IT,ECE"}
            ),
        }

    def clean_deadline(self):
        deadline = self.cleaned_data["deadline"]
        if deadline < timezone.localdate():
            raise forms.ValidationError("Deadline cannot be in the past.")
        return deadline

    def clean_allowed_branches(self):
        raw = self.cleaned_data["allowed_branches"].strip().upper()
        return raw or "ALL"


class InterviewRoundForm(forms.ModelForm):
    class Meta:
        model = InterviewRound
        fields = ("round_name", "scheduled_at", "result", "remarks")
        widgets = {
            "scheduled_at": forms.DateTimeInput(attrs={"type": "datetime-local"}),
            "remarks": forms.Textarea(attrs={"rows": 2}),
        }
