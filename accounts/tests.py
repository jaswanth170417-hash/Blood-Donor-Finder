from io import StringIO

from django.contrib.auth.models import User
from django.core.management import call_command
from django.core.management.base import CommandError
from django.test import TestCase, override_settings
from django.urls import reverse

from accounts.locations import get_india_locations
from blood_requests.models import BloodRequest
from blood_requests.forms import BloodRequestForm
from donors.models import Donor
from donors.forms import DonorForm, DonorSearchForm
from .models import UserProfile


@override_settings(
    DEBUG=True,
    STORAGES={
        "default": {"BACKEND": "django.core.files.storage.FileSystemStorage"},
        "staticfiles": {
            "BACKEND": "django.contrib.staticfiles.storage.StaticFilesStorage",
        },
    }
)
class RoleAccountTests(TestCase):
    def create_role_user(self, role, username=None):
        username = username or role
        user = User.objects.create_user(
            username=username,
            password="SafePassword123!",
            is_staff=role == "admin",
        )
        if role != "admin":
            UserProfile.objects.create(user=user, role=role)
        return user

    def create_request(self, user, patient_name="Patient"):
        return BloodRequest.objects.create(
            requested_by=user,
            patient_name=patient_name,
            blood_group="O+",
            hospital_name="City Hospital",
            location="North Ward",
            contact_number="9912345678",
            required_date="2027-01-15",
        )

    def test_registration_saves_selected_role_and_opens_role_dashboard(self):
        response = self.client.post(
            reverse("accounts:signup"),
            {
                "username": "newdonor",
                "email": "donor@example.com",
                "role": "donor",
                "password1": "SafePassword123!long",
                "password2": "SafePassword123!long",
            },
        )

        self.assertEqual(response.status_code, 302)
        self.assertEqual(response.headers["Location"], reverse("donors:donor_dashboard"))
        user = User.objects.get(username="newdonor")
        self.assertEqual(user.profile.role, "donor")

    def test_location_selects_cascade_through_indian_states_districts_and_cities(self):
        locations = get_india_locations()
        state = "Tamil Nadu"
        district = next(
            name for name in locations["districts"][state]
            if locations["cities"][state][name]
        )
        city = locations["cities"][state][district][0]
        search_form = DonorSearchForm(data={"state": state, "district": district, "city": city})

        self.assertTrue(search_form.is_valid(), search_form.errors)
        self.assertIn((district, district), search_form.fields["district"].choices)
        self.assertIn((city, city), search_form.fields["city"].choices)
        self.assertEqual(len(locations["states"]), 36)

    def test_donor_form_accepts_catalog_city_and_manual_city(self):
        locations = get_india_locations()
        state = "Tamil Nadu"
        district = next(
            name for name in locations["districts"][state]
            if locations["cities"][state][name]
        )
        city = locations["cities"][state][district][0]
        data = {
            "full_name": "Test Donor",
            "age": 30,
            "gender": "Other",
            "blood_group": "O+",
            "phone": "9876543210",
            "email": "donor@example.com",
            "state": state,
            "district": district,
            "city": city,
            "other_city": "",
            "address": "Test address",
            "availability": "on",
        }
        form = DonorForm(data=data)

        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.save(commit=False).city, city)

        data["city"] = "__other__"
        data["other_city"] = "Example Town"
        other_city_form = DonorForm(data=data)
        self.assertTrue(other_city_form.is_valid(), other_city_form.errors)
        self.assertEqual(other_city_form.save(commit=False).city, "Example Town")

    def test_blood_request_form_saves_selected_location_hierarchy(self):
        locations = get_india_locations()
        state = "Tamil Nadu"
        district = next(
            name for name in locations["districts"][state]
            if locations["cities"][state][name]
        )
        city = locations["cities"][state][district][0]
        form = BloodRequestForm(
            data={
                "patient_name": "Test Patient",
                "blood_group": "O+",
                "hospital_name": "City Hospital",
                "state": state,
                "district": district,
                "city": city,
                "other_city": "",
                "area": "Central Road",
                "contact_number": "9876543210",
                "required_date": "2027-01-15",
                "description": "",
            }
        )

        self.assertTrue(form.is_valid(), form.errors)
        blood_request = form.save()
        self.assertEqual(blood_request.location, f"Central Road, {city}, {district}, {state}")

    def test_single_login_routes_each_role_to_its_own_dashboard(self):
        destinations = {
            "donor": "donors:donor_dashboard",
            "requester": "donors:requester_dashboard",
            "hospital": "donors:hospital_dashboard",
            "admin": "accounts:admin_dashboard",
        }
        for role, destination in destinations.items():
            user = self.create_role_user(role)
            response = self.client.post(
                reverse("accounts:login"),
                {"username": user.username, "password": "SafePassword123!"},
            )
            self.assertEqual(response.status_code, 302)
            self.assertEqual(response.headers["Location"], reverse(destination))
            dashboard = self.client.get(reverse(destination))
            self.assertEqual(dashboard.status_code, 200)
            self.assertNotContains(dashboard, "Change password")
            if role == "donor":
                self.assertContains(dashboard, "Donor profile")
                self.assertNotContains(dashboard, "Request blood")
            elif role == "requester":
                self.assertContains(dashboard, "Request blood")
                self.assertNotContains(dashboard, reverse("donors:register"))
            elif role == "hospital":
                self.assertContains(dashboard, "New request")
                self.assertNotContains(dashboard, reverse("donors:register"))
            else:
                self.assertContains(dashboard, "Admin dashboard")
                self.assertNotContains(dashboard, reverse("donors:register"))
            self.client.logout()

    def test_role_dashboard_and_actions_are_restricted(self):
        requester = self.create_role_user("requester")
        self.client.force_login(requester)

        self.assertEqual(self.client.get(reverse("donors:donor_dashboard")).status_code, 403)
        self.assertEqual(self.client.get(reverse("donors:register")).status_code, 403)

        donor = self.create_role_user("donor", username="donor")
        self.client.force_login(donor)
        self.assertEqual(self.client.get(reverse("blood_requests:create")).status_code, 403)

    def test_dashboards_only_show_the_signed_in_users_requests(self):
        requester = self.create_role_user("requester")
        other_requester = self.create_role_user("requester", username="other")
        own_request = self.create_request(requester, "Own Patient")
        self.create_request(other_requester, "Other Patient")
        self.client.force_login(requester)

        response = self.client.get(reverse("donors:requester_dashboard"))

        self.assertEqual(response.status_code, 200)
        self.assertEqual(list(response.context["my_requests"]), [own_request])

    def test_admin_can_manage_app_data_without_django_admin(self):
        staff = self.create_role_user("admin")
        donor_user = self.create_role_user("donor", username="donor")
        donor = Donor.objects.create(
            user=donor_user,
            full_name="Test Donor",
            age=30,
            gender="Other",
            blood_group="O+",
            phone="9876543210",
            email="donor@example.com",
            state="State",
            district="District",
            city="City",
            address="Test address",
            availability=True,
        )
        blood_request = self.create_request(self.create_role_user("requester"))
        account = self.create_role_user("hospital")
        self.client.force_login(staff)

        dashboard = self.client.get(reverse("accounts:admin_dashboard"))
        self.assertEqual(dashboard.status_code, 200)
        self.assertContains(dashboard, "Test Donor")

        response = self.client.post(
            reverse("accounts:update_request_status", args=[blood_request.pk]),
            {"status": "Approved"},
        )
        self.assertEqual(response.status_code, 302)
        blood_request.refresh_from_db()
        self.assertEqual(blood_request.status, "Approved")

        self.client.post(reverse("accounts:toggle_donor_availability", args=[donor.pk]))
        donor.refresh_from_db()
        self.assertFalse(donor.availability)

        self.client.post(reverse("accounts:toggle_user_active", args=[account.pk]))
        account.refresh_from_db()
        self.assertFalse(account.is_active)

    def test_admin_dashboard_is_staff_only(self):
        requester = self.create_role_user("requester")
        response = self.client.get(reverse("accounts:admin_dashboard"))
        self.assertEqual(response.status_code, 302)
        self.assertEqual(
            response.headers["Location"],
            f"{reverse('accounts:login')}?next={reverse('accounts:admin_dashboard')}",
        )

        self.client.force_login(requester)
        self.assertEqual(self.client.get(reverse("accounts:admin_dashboard")).status_code, 403)

    def test_home_shows_active_request_summary_without_patient_contact_details(self):
        self.create_request(self.create_role_user("requester"), "Confidential Patient")
        rejected = self.create_request(
            self.create_role_user("requester", username="rejected"),
            "Rejected Patient",
        )
        rejected.status = "Rejected"
        rejected.save(update_fields=["status"])

        response = self.client.get(reverse("home"))

        self.assertContains(response, "City Hospital")
        self.assertContains(response, "North Ward")
        self.assertNotContains(response, "Confidential Patient")
        self.assertNotContains(response, "Rejected Patient")
        self.assertNotContains(response, "9912345678")
        self.assertContains(response, "<title>Blood Donor Finder India | Find Blood Donors Near You</title>")
        self.assertContains(response, 'name="description"')
        self.assertContains(response, 'class="theme-toggle"')

    def test_login_has_password_visibility_toggle(self):
        response = self.client.get(reverse("accounts:login"))

        self.assertContains(response, "Show password")
        self.assertContains(response, 'aria-controls="id_password"')
        self.assertContains(response, 'href="/static/css/style.css"')

    def test_password_can_be_changed_without_signing_out(self):
        user = self.create_role_user("requester")
        self.client.force_login(user)

        response = self.client.post(
            reverse("accounts:password_change"),
            {
                "old_password": "SafePassword123!",
                "new_password1": "ACompletelyNewPassword456!",
                "new_password2": "ACompletelyNewPassword456!",
            },
        )

        self.assertEqual(response.status_code, 302)
        user.refresh_from_db()
        self.assertTrue(user.check_password("ACompletelyNewPassword456!"))
        self.assertIn("_auth_user_id", self.client.session)

    def test_debug_command_creates_one_test_account_per_role(self):
        output = StringIO()

        call_command("create_test_users", stdout=output)

        expected = {
            "donor": ("donor123", "donor"),
            "patient": ("patient123", "requester"),
            "hospital": ("hospital123", "hospital"),
            "admin": ("admin123", None),
        }
        for username, (password, role) in expected.items():
            user = User.objects.get(username=username)
            self.assertTrue(user.check_password(password))
            self.assertEqual(user.is_staff, role is None)
            if role:
                self.assertEqual(user.profile.role, role)
        self.assertEqual(User.objects.count(), 4)
        self.assertIn("Administrator", output.getvalue())

        call_command("create_test_users", stdout=StringIO())
        self.assertEqual(User.objects.count(), 4)

    @override_settings(DEBUG=False)
    def test_demo_accounts_cannot_be_created_when_debug_is_disabled(self):
        with self.assertRaises(CommandError):
            call_command("create_test_users", stdout=StringIO())

    @override_settings(
        DATABASES={"default": {"ENGINE": "django.db.backends.postgresql"}}
    )
    def test_demo_accounts_cannot_be_created_in_postgresql(self):
        with self.assertRaises(CommandError):
            call_command("create_test_users", stdout=StringIO())
