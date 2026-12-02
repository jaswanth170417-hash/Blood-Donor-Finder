from django.urls import path
from .views import create_request
app_name = "blood_requests"
urlpatterns = [path("new/", create_request, name="create")]
