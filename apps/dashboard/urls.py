from django.urls import path

from . import views

app_name = "dashboard"

urlpatterns = [
    path("", views.home, name="home"),
    path("admin-panel/companies/", views.manage_companies, name="manage_companies"),
    path("admin-panel/companies/<int:pk>/toggle/", views.toggle_company_approval, name="toggle_company"),
    path("admin-panel/students/", views.manage_students, name="manage_students"),
    path("admin-panel/students/<int:pk>/toggle/", views.toggle_student_verification, name="toggle_student"),
    path("admin-panel/notices/create/", views.notice_create, name="notice_create"),
    path("admin-panel/export/placements/", views.export_placements_csv, name="export_placements"),
]
