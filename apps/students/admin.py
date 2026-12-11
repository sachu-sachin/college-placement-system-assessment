from django.contrib import admin

from .models import StudentProfile


@admin.register(StudentProfile)
class StudentProfileAdmin(admin.ModelAdmin):
    list_display = ("roll_number", "user", "branch", "cgpa", "active_backlogs", "is_placed", "is_verified")
    list_filter = ("branch", "is_placed", "is_verified", "graduation_year")
    search_fields = ("roll_number", "user__username", "user__first_name", "user__last_name", "skills")
