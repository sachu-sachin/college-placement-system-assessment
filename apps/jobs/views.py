from django.contrib import messages
from django.db import IntegrityError, transaction
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.decorators import role_required
from apps.accounts.models import User
from apps.companies.models import CompanyProfile
from apps.students.models import StudentProfile

from .forms import InterviewRoundForm, JobDriveForm
from .models import Application, InterviewRound, JobDrive


@role_required(User.Role.STUDENT, User.Role.COMPANY, User.Role.ADMIN)
def drive_list(request):
    drives = JobDrive.objects.select_related("company").all()
    student_profile = None
    applied_drive_ids = set()

    if request.user.is_student:
        student_profile = get_object_or_404(StudentProfile, user=request.user)
        applied_drive_ids = set(
            Application.objects.filter(student=student_profile).values_list("job_drive_id", flat=True)
        )
    elif request.user.is_company:
        company_profile = get_object_or_404(CompanyProfile, user=request.user)
        drives = drives.filter(company=company_profile)

    drive_rows = []
    for drive in drives:
        eligible, reasons = (True, [])
        if student_profile is not None:
            eligible, reasons = drive.check_eligibility(student_profile)
        drive_rows.append(
            {
                "drive": drive,
                "eligible": eligible,
                "reasons": reasons,
                "already_applied": drive.id in applied_drive_ids,
            }
        )

    return render(request, "jobs/drive_list.html", {"drive_rows": drive_rows})


@role_required(User.Role.STUDENT, User.Role.COMPANY, User.Role.ADMIN)
def drive_detail(request, pk):
    drive = get_object_or_404(JobDrive.objects.select_related("company"), pk=pk)
    eligible, reasons = (True, [])
    application = None

    if request.user.is_student:
        student = get_object_or_404(StudentProfile, user=request.user)
        eligible, reasons = drive.check_eligibility(student)
        application = Application.objects.filter(student=student, job_drive=drive).first()

    return render(
        request,
        "jobs/drive_detail.html",
        {
            "drive": drive,
            "eligible": eligible,
            "reasons": reasons,
            "application": application,
        },
    )


@role_required(User.Role.COMPANY)
def drive_create(request):
    company = get_object_or_404(CompanyProfile, user=request.user)
    if not company.is_approved:
        messages.warning(request, "Your company must be approved by TPO Admin before posting drives.")
        return redirect("dashboard:home")

    if request.method == "POST":
        form = JobDriveForm(request.POST)
        if form.is_valid():
            drive = form.save(commit=False)
            drive.company = company
            drive.save()
            messages.success(request, f"Job drive '{drive.title}' created.")
            return redirect("jobs:drive_detail", pk=drive.pk)
    else:
        form = JobDriveForm()
    return render(request, "jobs/drive_form.html", {"form": form, "title": "Post New Job Drive"})


@role_required(User.Role.COMPANY)
def drive_edit(request, pk):
    company = get_object_or_404(CompanyProfile, user=request.user)
    drive = get_object_or_404(JobDrive, pk=pk, company=company)
    if request.method == "POST":
        form = JobDriveForm(request.POST, instance=drive)
        if form.is_valid():
            form.save()
            messages.success(request, "Job drive updated.")
            return redirect("jobs:drive_detail", pk=drive.pk)
    else:
        form = JobDriveForm(instance=drive)
    return render(request, "jobs/drive_form.html", {"form": form, "title": f"Edit: {drive.title}"})


@role_required(User.Role.STUDENT)
@require_POST
def apply_to_drive(request, pk):
    student = get_object_or_404(StudentProfile, user=request.user)
    drive = get_object_or_404(JobDrive, pk=pk)

    eligible, reasons = drive.check_eligibility(student)
    if not eligible:
        messages.error(request, "You are not eligible: " + " ".join(reasons))
        return redirect("jobs:drive_detail", pk=pk)

    Application.objects.create(student=student, job_drive=drive)
    messages.success(request, f"Successfully applied to {drive.title} at {drive.company.company_name}.")

    return redirect("jobs:my_applications")


@role_required(User.Role.STUDENT)
def my_applications(request):
    student = get_object_or_404(StudentProfile, user=request.user)
    applications = (
        Application.objects.filter(student=student)
        .select_related("job_drive", "job_drive__company")
        .prefetch_related("rounds")
    )
    return render(request, "jobs/my_applications.html", {"applications": applications})


@role_required(User.Role.COMPANY, User.Role.ADMIN)
def drive_applicants(request, pk):
    drive = get_object_or_404(JobDrive.objects.select_related("company"), pk=pk)

    applications = (
        Application.objects.filter(job_drive=drive)
        .select_related("student", "student__user")
        .prefetch_related("rounds")
    )
    status_filter = request.GET.get("status", "").upper()
    if status_filter in dict(Application.Status.choices):
        applications = applications.filter(status=status_filter)

    return render(
        request,
        "jobs/drive_applicants.html",
        {
            "drive": drive,
            "applications": applications,
            "status_choices": Application.Status.choices,
            "selected_status": status_filter,
        },
    )


@role_required(User.Role.COMPANY, User.Role.ADMIN)
@require_POST
@transaction.atomic
def update_application_status(request, app_id):
    application = get_object_or_404(
        Application.objects.select_related("job_drive__company", "student"),
        pk=app_id,
    )
    if request.user.is_company and application.job_drive.company.user_id != request.user.id:
        messages.error(request, "Permission denied.")
        return redirect("jobs:drive_list")

    new_status = request.POST.get("status", "").upper()
    if new_status not in dict(Application.Status.choices):
        messages.error(request, "Invalid application status.")
        return redirect("jobs:drive_applicants", pk=application.job_drive_id)

    application.status = new_status
    application.save(update_fields=["status", "updated_at"])

    student = application.student
    has_selected = Application.objects.filter(
        student=student, status=Application.Status.SELECTED
    ).exists()
    if student.is_placed != has_selected:
        student.is_placed = has_selected

    messages.success(
        request,
        f"Updated {student.roll_number} status to {application.get_status_display()}.",
    )
    return redirect("jobs:drive_applicants", pk=application.job_drive_id)


@role_required(User.Role.COMPANY, User.Role.ADMIN)
def schedule_round(request, app_id):
    application = get_object_or_404(
        Application.objects.select_related("job_drive__company", "student__user"),
        pk=app_id,
    )
    if request.user.is_company and application.job_drive.company.user_id != request.user.id:
        messages.error(request, "Permission denied.")
        return redirect("jobs:drive_list")

    if request.method == "POST":
        form = InterviewRoundForm(request.POST)
        if form.is_valid():
            round_obj = form.save(commit=False)
            round_obj.application = application
            round_obj.save()
            messages.success(request, f"Interview round '{round_obj.round_name}' saved.")
            return redirect("jobs:drive_applicants", pk=application.job_drive_id)
    else:
        form = InterviewRoundForm()

    return render(
        request,
        "jobs/round_form.html",
        {"form": form, "application": application},
    )


@role_required(User.Role.COMPANY, User.Role.ADMIN)
@require_POST
def update_round_result(request, round_id):
    round_obj = get_object_or_404(
        InterviewRound.objects.select_related("application__job_drive__company"),
        pk=round_id,
    )
    if request.user.is_company and round_obj.application.job_drive.company.user_id != request.user.id:
        messages.error(request, "Permission denied.")
        return redirect("jobs:drive_list")

    new_result = request.POST.get("result", "").upper()
    if new_result in dict(InterviewRound.Result.choices):
        round_obj.result = new_result
        round_obj.save(update_fields=["result"])
        messages.success(request, f"Updated {round_obj.round_name} result to {round_obj.get_result_display()}.")

    return redirect("jobs:drive_applicants", pk=round_obj.application.job_drive_id)
