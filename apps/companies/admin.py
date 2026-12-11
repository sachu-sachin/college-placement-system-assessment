from django.contrib import admin

from .models import CompanyProfile


@admin.register(CompanyProfile)
class CompanyProfileAdmin(admin.ModelAdmin):
    list_display = ("company_name", "industry", "hr_name", "is_approved", "created_at")
    list_filter = ("is_approved", "industry")
    search_fields = ("company_name", "hr_name", "user__email")
