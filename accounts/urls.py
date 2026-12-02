from django.urls import path
from django.contrib.auth.views import LogoutView
from .views import (
    SingleLoginView,
    admin_dashboard,
    password_change,
    password_change_done,
    signup_view,
    toggle_donor_availability,
    toggle_user_active,
    update_request_status,
)
app_name = "accounts"
urlpatterns = [
    path("register/", signup_view, name="signup"),
    path("login/", SingleLoginView.as_view(), name="login"),
    path("dashboard/admin/", admin_dashboard, name="admin_dashboard"),
    path(
        "dashboard/admin/requests/<int:request_id>/status/",
        update_request_status,
        name="update_request_status",
    ),
    path(
        "dashboard/admin/donors/<int:donor_id>/availability/",
        toggle_donor_availability,
        name="toggle_donor_availability",
    ),
    path(
        "dashboard/admin/users/<int:user_id>/active/",
        toggle_user_active,
        name="toggle_user_active",
    ),
    path("password/change/", password_change, name="password_change"),
    path("password/change/done/", password_change_done, name="password_change_done"),
    path("logout/", LogoutView.as_view(), name="logout"),
]
