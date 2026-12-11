from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("login/", views.CustomLoginView.as_view(), name="login"),
    path("logout/", views.CustomLogoutView.as_view(), name="logout"),
    path("register/student/", views.register_student, name="register_student"),
    path("register/company/", views.register_company, name="register_company"),
]
