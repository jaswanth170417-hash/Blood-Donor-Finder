from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.shortcuts import render, redirect
from accounts.models import get_user_role
from .forms import BloodRequestForm

@login_required
def create_request(request):
    if get_user_role(request.user) not in ("requester", "hospital", "legacy"):
        raise PermissionDenied
    form = BloodRequestForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        blood_request = form.save(commit=False)
        blood_request.requested_by = request.user
        blood_request.save()
        messages.success(request, "Your blood request has been submitted for review.")
        return redirect("donors:dashboard")
    return render(request, "blood_requests/create.html", {"form": form})
