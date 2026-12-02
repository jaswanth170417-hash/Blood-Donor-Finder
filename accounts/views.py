from django.contrib import messages
from django.contrib.auth import login, update_session_auth_hash
from django.contrib.auth.decorators import login_required
from django.contrib.auth.forms import PasswordChangeForm
from django.contrib.auth.models import User
from django.contrib.auth.views import LoginView
from django.core.exceptions import PermissionDenied
from django.core.paginator import Paginator
from django.db import transaction
from django.shortcuts import get_object_or_404, render, redirect
from django.urls import reverse
from django.views.decorators.http import require_POST
from blood_requests.models import BloodRequest
from donors.models import Donor
from .forms import SignUpForm
from .models import UserProfile, get_user_role


def role_dashboard_url(role):
    dashboard_names = {
        "donor": "donors:donor_dashboard",
        "requester": "donors:requester_dashboard",
        "hospital": "donors:hospital_dashboard",
        "admin": "accounts:admin_dashboard",
    }
    return reverse(dashboard_names.get(role, "donors:dashboard"))


def staff_required(request):
    if not request.user.is_staff:
        raise PermissionDenied


def signup_view(request):
    if request.user.is_authenticated:
        return redirect("donors:dashboard")
    form = SignUpForm(request.POST or None)
    if request.method == "POST" and form.is_valid():
        with transaction.atomic():
            user = form.save()
        login(request, user)
        messages.success(request, "Your account has been created.")
        return redirect(role_dashboard_url(form.cleaned_data["role"]))
    return render(request, "accounts/signup.html", {"form": form})


class SingleLoginView(LoginView):
    template_name = "accounts/login.html"

    def dispatch(self, request, *args, **kwargs):
        if request.user.is_authenticated:
            return redirect(role_dashboard_url(get_user_role(request.user)))
        return super().dispatch(request, *args, **kwargs)

    def get_context_data(self, **kwargs):
        context = super().get_context_data(**kwargs)
        context["role_description"] = "Sign in once. We will open the dashboard for your account."
        return context

    def get_success_url(self):
        next_url = self.get_redirect_url()
        if next_url:
            return next_url
        return role_dashboard_url(get_user_role(self.request.user))


@login_required
def admin_dashboard(request):
    staff_required(request)
    users = User.objects.select_related("profile").order_by("username")
    user_page = Paginator(users, 25).get_page(request.GET.get("users_page"))
    for user in user_page:
        role = get_user_role(user)
        user.dashboard_role = {
            "admin": "Administrator",
            "legacy": "Legacy account",
            **dict(UserProfile.ROLE_CHOICES),
        }.get(role, role)

    context = {
        "donor_count": Donor.objects.count(),
        "available_count": Donor.objects.filter(availability=True).count(),
        "request_count": BloodRequest.objects.count(),
        "pending_count": BloodRequest.objects.filter(status="Pending").count(),
        "request_status_choices": BloodRequest.STATUS_CHOICES,
        "users_page": user_page,
        "donors_page": Paginator(
            Donor.objects.select_related("user").order_by("-created_at"), 25
        ).get_page(request.GET.get("donors_page")),
        "requests_page": Paginator(
            BloodRequest.objects.select_related("requested_by"), 25
        ).get_page(request.GET.get("requests_page")),
    }
    return render(request, "accounts/admin_dashboard.html", context)


@login_required
@require_POST
def update_request_status(request, request_id):
    staff_required(request)
    blood_request = get_object_or_404(BloodRequest, pk=request_id)
    status = request.POST.get("status")
    if status not in dict(BloodRequest.STATUS_CHOICES):
        messages.error(request, "Choose a valid request status.")
        return redirect("accounts:admin_dashboard")
    blood_request.status = status
    blood_request.save(update_fields=["status"])
    messages.success(request, f"Request status updated to {status}.")
    return redirect("accounts:admin_dashboard")


@login_required
@require_POST
def toggle_donor_availability(request, donor_id):
    staff_required(request)
    donor = get_object_or_404(Donor, pk=donor_id)
    donor.availability = not donor.availability
    donor.save(update_fields=["availability"])
    messages.success(request, f"{donor.full_name}'s availability was updated.")
    return redirect("accounts:admin_dashboard")


@login_required
@require_POST
def toggle_user_active(request, user_id):
    staff_required(request)
    account = get_object_or_404(User, pk=user_id)
    if account == request.user or account.is_superuser:
        messages.error(request, "You cannot disable your own account or a superuser.")
        return redirect("accounts:admin_dashboard")
    account.is_active = not account.is_active
    account.save(update_fields=["is_active"])
    state = "enabled" if account.is_active else "disabled"
    messages.success(request, f"{account.username}'s account was {state}.")
    return redirect("accounts:admin_dashboard")


@login_required
def password_change(request):
    form = PasswordChangeForm(user=request.user, data=request.POST or None)
    if request.method == "POST" and form.is_valid():
        user = form.save()
        update_session_auth_hash(request, user)
        messages.success(request, "Your password has been changed.")
        return redirect("accounts:password_change_done")
    return render(request, "accounts/password_change.html", {"form": form})


@login_required
def password_change_done(request):
    return render(request, "accounts/password_change_done.html")
