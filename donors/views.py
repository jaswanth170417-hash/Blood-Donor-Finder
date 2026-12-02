from django.contrib import messages
from django.contrib.auth.decorators import login_required
from django.core.exceptions import PermissionDenied
from django.db.models import Count
from django.shortcuts import render, redirect
from django.utils import timezone
from accounts.models import get_user_role
from .forms import DonorForm, DonorSearchForm
from .models import Donor
from blood_requests.models import BloodRequest

def home(request):
    context = {
        "donor_count": Donor.objects.count(),
        "available_count": Donor.objects.filter(availability=True).count(),
        "request_count": BloodRequest.objects.count(),
        "latest_requests": BloodRequest.objects.filter(
            required_date__gte=timezone.localdate()
        ).exclude(status="Rejected")[:6],
    }
    return render(request, "home.html", context)

@login_required
def donor_register(request):
    if get_user_role(request.user) not in ("donor", "legacy"):
        raise PermissionDenied
    instance = Donor.objects.filter(user=request.user).first()
    form = DonorForm(request.POST or None, instance=instance)
    if request.method == "POST" and form.is_valid():
        donor = form.save(commit=False)
        donor.user = request.user
        donor.email = request.user.email or form.cleaned_data["email"]
        donor.save()
        messages.success(request, "Your donor profile has been saved.")
        return redirect("donors:search")
    return render(request, "donors/register.html", {"form": form, "editing": bool(instance)})

def donor_search(request):
    form = DonorSearchForm(request.GET or None)
    donors = Donor.objects.filter(availability=True).select_related("user")
    if form.is_valid():
        for field in ("blood_group", "state", "district", "city"):
            value = form.cleaned_data.get(field)
            if value:
                lookup = "blood_group" if field == "blood_group" else f"{field}__icontains"
                donors = donors.filter(**{lookup: value})
    else:
        donors = donors.none()
    return render(request, "donors/search.html", {"form": form, "donors": donors[:100]})

@login_required
def my_dashboard(request):
    role = get_user_role(request.user)
    if role == "admin":
        return redirect("accounts:admin_dashboard")
    if role == "requester":
        return redirect("donors:requester_dashboard")
    if role == "hospital":
        return redirect("donors:hospital_dashboard")
    if role == "donor":
        return redirect("donors:donor_dashboard")
    donor = Donor.objects.filter(user=request.user).first()
    my_requests = BloodRequest.objects.filter(requested_by=request.user)
    return render(request, "dashboard.html", {"donor": donor, "my_requests": my_requests})


@login_required
def donor_dashboard(request):
    if get_user_role(request.user) != "donor":
        raise PermissionDenied
    donor = Donor.objects.filter(user=request.user).first()
    return render(request, "donors/dashboard.html", {"donor": donor})


@login_required
def requester_dashboard(request):
    if get_user_role(request.user) != "requester":
        raise PermissionDenied
    my_requests = BloodRequest.objects.filter(requested_by=request.user)
    return render(request, "accounts/requester_dashboard.html", {"my_requests": my_requests})


@login_required
def hospital_dashboard(request):
    if get_user_role(request.user) != "hospital":
        raise PermissionDenied
    my_requests = BloodRequest.objects.filter(requested_by=request.user)
    return render(
        request,
        "accounts/hospital_dashboard.html",
        {"my_requests": my_requests, "pending_count": my_requests.filter(status="Pending").count()},
    )
