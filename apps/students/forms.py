from django import forms

from .models import StudentProfile


class StudentProfileForm(forms.ModelForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)

    class Meta:
        model = StudentProfile
        fields = (
            "branch",
            "cgpa",
            "active_backlogs",
            "graduation_year",
            "phone",
            "skills",
            "resume",
        )
        widgets = {
            "skills": forms.Textarea(attrs={"rows": 3, "placeholder": "Python, Django, MySQL, JavaScript"}),
        }

    def __init__(self, *args, **kwargs):
        super().__init__(*args, **kwargs)
        if self.instance and self.instance.user_id:
            self.fields["first_name"].initial = self.instance.user.first_name
            self.fields["last_name"].initial = self.instance.user.last_name

    def clean_resume(self):
        resume = self.cleaned_data.get("resume")
        if resume and hasattr(resume, "name"):
            if not resume.name.lower().endswith(".pdf"):
                raise forms.ValidationError("Only PDF resumes are allowed.")
            if resume.size > 5 * 1024 * 1024:
                raise forms.ValidationError("Resume file size must be under 5 MB.")

    def save(self, commit=True):
        profile = super().save(commit=False)
        user = profile.user
        user.first_name = self.cleaned_data["first_name"]
        user.last_name = self.cleaned_data["last_name"]
        if commit:
            user.save()
            profile.save()
        return profile
