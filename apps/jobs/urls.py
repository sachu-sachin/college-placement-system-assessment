from django.urls import path

from . import views

app_name = "jobs"

urlpatterns = [
    path("", views.drive_list, name="drive_list"),
    path("create/", views.drive_create, name="drive_create"),
    path("<int:pk>/", views.drive_detail, name="drive_detail"),
    path("<int:pk>/edit/", views.drive_edit, name="drive_edit"),
    path("<int:pk>/apply/", views.apply_to_drive, name="apply_drive"),
    path("<int:pk>/applicants/", views.drive_applicants, name="drive_applicants"),
    path("my-applications/", views.my_applications, name="my_applications"),
    path("application/<int:app_id>/status/", views.update_application_status, name="update_status"),
    path("application/<int:app_id>/round/", views.schedule_round, name="schedule_round"),
    path("round/<int:round_id>/result/", views.update_round_result, name="update_round_result"),
]
