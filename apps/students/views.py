from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.decorators import role_required
from apps.accounts.models import User

from .forms import StudentProfileForm
from .models import StudentProfile


@role_required(User.Role.STUDENT)
def student_profile_view(request):
    profile = get_object_or_404(StudentProfile, user=request.user)
    if request.method == "POST":
        form = StudentProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Your profile has been updated.")
            return redirect("students:profile")
    else:
        form = StudentProfileForm(instance=profile)
    return render(request, "students/profile.html", {"form": form, "profile": profile})
