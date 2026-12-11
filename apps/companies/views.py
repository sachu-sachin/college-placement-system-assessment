from django.contrib import messages
from django.shortcuts import get_object_or_404, redirect, render

from apps.accounts.decorators import role_required
from apps.accounts.models import User

from .forms import CompanyProfileForm
from .models import CompanyProfile


@role_required(User.Role.COMPANY)
def company_profile_view(request):
    profile = get_object_or_404(CompanyProfile, user=request.user)
    if request.method == "POST":
        form = CompanyProfileForm(request.POST, request.FILES, instance=profile)
        if form.is_valid():
            form.save()
            messages.success(request, "Company profile updated.")
            return redirect("companies:profile")
    else:
        form = CompanyProfileForm(instance=profile)
    return render(request, "companies/profile.html", {"form": form, "profile": profile})
