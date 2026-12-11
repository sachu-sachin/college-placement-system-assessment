from django import forms

from .models import CompanyProfile


class CompanyProfileForm(forms.ModelForm):
    class Meta:
        model = CompanyProfile
        fields = (
            "company_name",
            "industry",
            "website",
            "hr_name",
            "hr_contact",
            "description",
            "logo",
        )
        widgets = {
            "description": forms.Textarea(attrs={"rows": 4}),
        }
