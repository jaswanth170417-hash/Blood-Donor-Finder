from django.urls import path
from . import views
app_name = "donors"
urlpatterns = [
    path("register/", views.donor_register, name="register"),
    path("search/", views.donor_search, name="search"),
    path("dashboard/", views.my_dashboard, name="dashboard"),
    path("dashboard/donor/", views.donor_dashboard, name="donor_dashboard"),
    path("dashboard/requester/", views.requester_dashboard, name="requester_dashboard"),
    path("dashboard/hospital/", views.hospital_dashboard, name="hospital_dashboard"),
]
