from django.contrib import messages
from django.contrib.auth import login
from django.contrib.auth.views import LoginView, LogoutView
from django.shortcuts import redirect, render

from .forms import CompanyRegistrationForm, StudentRegistrationForm


class CustomLoginView(LoginView):
    template_name = "accounts/login.html"
    redirect_authenticated_user = True


class CustomLogoutView(LogoutView):
    pass


def register_student(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    if request.method == "POST":
        form = StudentRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.success(request, "Student account created! Please upload your resume to apply for drives.")
            return redirect("students:profile")
    else:
        form = StudentRegistrationForm()
    return render(request, "accounts/register_student.html", {"form": form})


def register_company(request):
    if request.user.is_authenticated:
        return redirect("dashboard:home")
    if request.method == "POST":
        form = CompanyRegistrationForm(request.POST)
        if form.is_valid():
            user = form.save()
            login(request, user)
            messages.info(
                request,
                "Company registered! Your account is pending TPO Admin approval before posting drives.",
            )
            return redirect("dashboard:home")
    else:
        form = CompanyRegistrationForm()
    return render(request, "accounts/register_company.html", {"form": form})
