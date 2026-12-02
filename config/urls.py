from django.contrib import admin
from django.urls import path, include
from donors import views as donor_views

urlpatterns = [
    path("admin/", admin.site.urls),
    path("", donor_views.home, name="home"),
    path("donors/", include("donors.urls")),
    path("accounts/", include("accounts.urls")),
    path("blood-requests/", include("blood_requests.urls")),
]
