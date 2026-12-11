from django.contrib import admin

from .models import Application, InterviewRound, JobDrive


@admin.register(JobDrive)
class JobDriveAdmin(admin.ModelAdmin):
    list_display = ("title", "company", "package_lpa", "min_cgpa", "deadline", "status")
    list_filter = ("status", "company")
    search_fields = ("title", "company__company_name", "location")


@admin.register(Application)
class ApplicationAdmin(admin.ModelAdmin):
    list_display = ("student", "job_drive", "status", "applied_at")
    list_filter = ("status", "job_drive")
    search_fields = ("student__roll_number", "job_drive__title")


@admin.register(InterviewRound)
class InterviewRoundAdmin(admin.ModelAdmin):
    list_display = ("application", "round_name", "scheduled_at", "result")
    list_filter = ("result",)
