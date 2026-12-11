from django import forms
from django.contrib.auth.forms import UserCreationForm
from django.db import transaction

from apps.companies.models import CompanyProfile
from apps.students.models import BRANCH_CHOICES, StudentProfile

from .models import User


class StudentRegistrationForm(UserCreationForm):
    first_name = forms.CharField(max_length=50, required=True)
    last_name = forms.CharField(max_length=50, required=True)
    email = forms.EmailField(required=True)
    roll_number = forms.CharField(max_length=30, required=True)
    branch = forms.ChoiceField(choices=BRANCH_CHOICES, required=True)
    cgpa = forms.DecimalField(max_digits=4, decimal_places=2, min_value=0, max_value=10)
    active_backlogs = forms.IntegerField(min_value=0, initial=0)
    graduation_year = forms.IntegerField(min_value=2024, max_value=2035, initial=2027)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "first_name", "last_name", "email")

    def clean_roll_number(self):
        roll = self.cleaned_data["roll_number"].strip().upper()
        if StudentProfile.objects.filter(roll_number=roll).exists():
            raise forms.ValidationError("A student with this roll number already exists.")
        return roll

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.STUDENT
        if commit:
            user.save()
            StudentProfile.objects.create(
                user=user,
                roll_number=self.cleaned_data["roll_number"],
                branch=self.cleaned_data["branch"],
                cgpa=self.cleaned_data["cgpa"],
                active_backlogs=self.cleaned_data["active_backlogs"],
                graduation_year=self.cleaned_data["graduation_year"],
            )
        return user


class CompanyRegistrationForm(UserCreationForm):
    email = forms.EmailField(required=True)
    company_name = forms.CharField(max_length=150, required=True)
    industry = forms.CharField(max_length=100, required=False)
    website = forms.URLField(required=False)
    hr_name = forms.CharField(max_length=100, required=True)
    hr_contact = forms.CharField(max_length=50, required=False)

    class Meta(UserCreationForm.Meta):
        model = User
        fields = ("username", "email")

    @transaction.atomic
    def save(self, commit=True):
        user = super().save(commit=False)
        user.role = User.Role.COMPANY
        if commit:
            user.save()
            CompanyProfile.objects.create(
                user=user,
                company_name=self.cleaned_data["company_name"],
                industry=self.cleaned_data.get("industry", ""),
                website=self.cleaned_data.get("website", ""),
                hr_name=self.cleaned_data["hr_name"],
                hr_contact=self.cleaned_data.get("hr_contact", ""),
                is_approved=False,
            )
        return user
