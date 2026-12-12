from django.urls import path

from . import views

app_name = "accounts"

urlpatterns = [
    path("register/", views.register, name="register"),
    path("profile/", views.profile, name="profile"),
    path("profile/edit/", views.edit_profile, name="edit_profile"),
    path("library/", views.library, name="library"),
    path("library/<int:progress_id>/update/", views.update_progress, name="update_progress"),
    path("dashboard/", views.dashboard, name="dashboard"),
]