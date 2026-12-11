import csv

from django.contrib import messages
from django.db.models import Avg, Count, Max, Q
from django.http import HttpResponse
from django.shortcuts import get_object_or_404, redirect, render
from django.views.decorators.http import require_POST

from apps.accounts.decorators import role_required
from apps.accounts.models import User
from apps.companies.models import CompanyProfile
from apps.jobs.models import Application, JobDrive
from apps.students.models import StudentProfile

from .forms import NoticeForm
from .models import Notice


def home(request):
    if not request.user.is_authenticated:
        open_drives_count = JobDrive.objects.filter(status=JobDrive.Status.OPEN).count()
        companies_count = CompanyProfile.objects.filter(is_approved=True).count()
        placed_count = StudentProfile.objects.filter(is_placed=True).count()
        return render(
            request,
            "dashboard/landing.html",
            {
                "open_drives_count": open_drives_count,
                "companies_count": companies_count,
                "placed_count": placed_count,
            },
        )

    user = request.user
    if user.is_tpo_admin:
        total_students = StudentProfile.objects.count()
        placed_students = StudentProfile.objects.filter(is_placed=True).count()
        placement_rate = round((placed_students / total_students) * 100, 1) if total_students else 0.0
        selected_apps = Application.objects.filter(status=Application.Status.SELECTED)
        pkg_stats = selected_apps.aggregate(
            avg_pkg=Avg("job_drive__package_lpa"),
            max_pkg=Max("job_drive__package_lpa"),
        )
        branch_stats = (
            StudentProfile.objects.values("branch")
            .annotate(
                total=Count("id"),
                placed=Count("id", filter=Q(is_placed=True)),
            )
            .order_by("branch")
        )
        pending_companies = CompanyProfile.objects.filter(is_approved=False).count()
        open_drives = JobDrive.objects.filter(status=JobDrive.Status.OPEN).count()
        notices = Notice.objects.all()[:5]

        return render(
            request,
            "dashboard/admin_dashboard.html",
            {
                "total_students": total_students,
                "placed_students": placed_students,
                "placement_rate": placement_rate,
                "avg_pkg": pkg_stats["avg_pkg"] or 0,
                "max_pkg": pkg_stats["max_pkg"] or 0,
                "branch_summary": branch_stats,
                "pending_companies": pending_companies,
                "open_drives": open_drives,
                "notices": notices,
            },
        )

    if user.is_company:
        company = get_object_or_404(CompanyProfile, user=user)
        drives = JobDrive.objects.filter(company=company)
        total_applicants = Application.objects.filter(job_drive__company=company).count()
        selected_count = Application.objects.filter(
            job_drive__company=company, status=Application.Status.SELECTED
        ).count()
        notices = Notice.objects.filter(
            target_role__in=[Notice.TargetRole.ALL, Notice.TargetRole.COMPANY]
        )[:5]
        return render(
            request,
            "dashboard/company_dashboard.html",
            {
                "company": company,
                "drives": drives[:5],
                "drives_count": drives.count(),
                "total_applicants": total_applicants,
                "selected_count": selected_count,
                "notices": notices,
            },
        )

    # Student dashboard
    student = get_object_or_404(StudentProfile, user=user)
    applications = Application.objects.filter(student=student).select_related(
        "job_drive", "job_drive__company"
    )
    open_drives = JobDrive.objects.filter(status=JobDrive.Status.OPEN).count()
    notices = Notice.objects.filter(
        target_role__in=[Notice.TargetRole.ALL, Notice.TargetRole.STUDENT]
    )[:5]
    return render(
        request,
        "dashboard/student_dashboard.html",
        {
            "student": student,
            "applications": applications[:5],
            "applied_count": applications.count(),
            "shortlisted_count": applications.filter(status=Application.Status.SHORTLISTED).count(),
            "selected_count": applications.filter(status=Application.Status.SELECTED).count(),
            "open_drives": open_drives,
            "notices": notices,
        },
    )


@role_required(User.Role.ADMIN)
def manage_companies(request):
    companies = CompanyProfile.objects.select_related("user").order_by("is_approved", "company_name")
    return render(request, "dashboard/manage_companies.html", {"companies": companies})


@role_required(User.Role.ADMIN)
@require_POST
def toggle_company_approval(request, pk):
    company = get_object_or_404(CompanyProfile, pk=pk)
    company.is_approved = not company.is_approved
    company.save(update_fields=["is_approved"])
    state = "approved" if company.is_approved else "revoked"
    messages.success(request, f"{company.company_name} approval {state}.")
    return redirect("dashboard:manage_companies")


@role_required(User.Role.ADMIN)
def manage_students(request):
    students = StudentProfile.objects.select_related("user").order_by("roll_number")
    return render(request, "dashboard/manage_students.html", {"students": students})


@role_required(User.Role.ADMIN)
@require_POST
def toggle_student_verification(request, pk):
    student = get_object_or_404(StudentProfile, pk=pk)
    student.is_verified = not student.is_verified
    student.save(update_fields=["is_verified"])
    state = "verified" if student.is_verified else "unverified"
    messages.success(request, f"Student {student.roll_number} marked as {state}.")
    return redirect("dashboard:manage_students")


@role_required(User.Role.ADMIN)
def notice_create(request):
    if request.method == "POST":
        form = NoticeForm(request.POST)
        if form.is_valid():
            notice = form.save(commit=False)
            notice.created_by = request.user
            notice.save()
            messages.success(request, "Notice published.")
            return redirect("dashboard:home")
    else:
        form = NoticeForm()
    return render(request, "dashboard/notice_form.html", {"form": form})


@role_required(User.Role.ADMIN)
def export_placements_csv(request):
    response = HttpResponse(content_type="text/csv")
    response["Content-Disposition"] = 'attachment; filename="placed_students_report.csv"'

    writer = csv.writer(response)
    writer.writerow(
        ["Roll Number", "Student Name", "Branch", "CGPA", "Company", "Job Title", "Package (LPA)", "Selected At"]
    )

    selected_apps = (
        Application.objects.filter(status=Application.Status.SELECTED)
        .select_related("student", "student__user", "job_drive", "job_drive__company")
        .order_by("student__roll_number")
    )
    for app in selected_apps:
        writer.writerow(
            [
                app.student.roll_number,
                app.student.user.get_full_name() or app.student.user.username,
                app.student.branch,
                app.student.cgpa,
                app.job_drive.company.company_name,
                app.job_drive.title,
                app.job_drive.package_lpa,
                app.updated_at.strftime("%Y-%m-%d"),
            ]
        )

    return response
