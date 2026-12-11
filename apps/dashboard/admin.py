from django.contrib import admin

from .models import Notice


@admin.register(Notice)
class NoticeAdmin(admin.ModelAdmin):
    list_display = ("title", "target_role", "created_by", "created_at")
    list_filter = ("target_role",)
