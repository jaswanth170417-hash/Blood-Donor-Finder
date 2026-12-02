# Blood Donor Finder

A beginner-friendly Django application using HTML, CSS, JavaScript and PostgreSQL (Supabase-compatible). It connects patients with blood donors based on blood group and location, making blood donation requests and donor searching easier.

## 1. Requirements
- Python 3.10+
- A Supabase project (or local PostgreSQL for development)
- Git / terminal

## 2. Create environment and install packages

```bash
python -m venv .venv
# Windows PowerShell:
.venv\Scripts\Activate.ps1
# macOS/Linux:
source .venv/bin/activate
pip install -r requirements.txt
```

## 3. Configure Supabase

1. Create a project at https://supabase.com/.
2. Open **Project Settings → Database → Connection string → URI**.
3. Copy `.env.example` to `.env`.
4. Set `SECRET_KEY`, `DEBUG`, `ALLOWED_HOSTS`, and `DATABASE_URL`.
5. Replace the placeholder password and project host with your actual connection details. URL-encode special characters in the password (for example, `@` becomes `%40`).
6. Keep `.env` private. It is excluded by `.gitignore`; never commit it or paste it into frontend code.

For local development, the project automatically uses SQLite if `DATABASE_URL` is not set. For Supabase PostgreSQL, `sslmode=require` is enabled.

## 4. Create tables and staff account

```bash
python manage.py check
python manage.py makemigrations donors blood_requests
python manage.py migrate
python manage.py createsuperuser
```

Sign in at `/accounts/login/`. Staff and superuser accounts are sent to the in-app admin dashboard, where they can review requests, manage donor availability, and view or disable user accounts without opening Django admin.

## 5. Run the website

```bash
python manage.py runserver
```

Open http://127.0.0.1:8000/

### Local demo logins

For local development only, create demo accounts with:

```bash
python manage.py create_test_users
```

This command requires `DEBUG=True` and a local SQLite database. It creates `donor` / `donor123`, `patient` / `patient123`, `hospital` / `hospital123`, and `admin` / `admin123`. Existing accounts are left unchanged. Never use these shared demo passwords on a public deployment.

## Deploy on Render

- Build command: `pip install -r requirements.txt && python manage.py collectstatic --noinput`
- Start command: `python manage.py migrate --noinput && gunicorn config.wsgi:application`
- Set `SECRET_KEY` to a new, unique value and `DATABASE_URL` to your database connection string in Render's environment settings.
- Render's hostname is added to `ALLOWED_HOSTS` automatically, and debug mode is disabled on Render.
- Configure `DATABASE_URL` with a persistent database; Render's default SQLite database is ephemeral.

The WSGI application is in `config/wsgi.py`; set the Render start command to the module shown above.

## Main routes
- `/` — Home
- `/donors/search/` — Search available donors
- `/donors/register/` — Create/update your donor profile (login required)
- `/accounts/register/` — Create user account
- `/accounts/login/` — Single login; redirects to the signed-in user's dashboard
- `/accounts/password/change/` — Change your password while signed in
- `/blood-requests/new/` — Submit a blood request (login required)
- `/donors/dashboard/` — Your profile and submitted requests (login required)
- `/accounts/dashboard/admin/` — Staff-only dashboard to review requests, donors, and user accounts
- `/admin/` — Optional Django admin site (staff/superuser)

## Database notes
- Django ORM is used for all application data access.
- `Donor.user` is a one-to-one relationship with Django's built-in user.
- New accounts choose a donor, requester, or hospital/organization role. One login checks the signed-in account and routes it to the correct dashboard; administrator access is limited to Django staff/superusers.
- The home page shows active request summaries without exposing patient names or phone numbers. Staff can review complete request details and update statuses from the in-app admin dashboard without opening Django admin.
- State, district, and city selectors use the bundled GeoNames India dataset. City choices include populated places over 500 residents and administrative seats; unlisted cities can be entered manually. GeoNames data is licensed under CC BY 4.0 and credited in the site footer.
- Page-specific SEO titles and descriptions are provided; private account pages are marked `noindex`.
- The theme toggle supports light and dark modes and remembers the selection in the browser.
- In local development, run `python manage.py create_test_users` to create the role-specific demo accounts. The command is limited to `DEBUG=True` and SQLite.
- `BloodRequest.requested_by` links a request to the logged-in user.
- Django's built-in authentication hashes passwords; the app never stores raw passwords.
- Donor search cards show name, blood group, city/district/state and availability. Phone numbers and addresses are not displayed in public search. The contact link is available only after login.
- Admin approval/rejection is implemented through the `status` field and Django admin's editable list column.

## Important project/demo limitations
This is a functional academic starter, not a certified emergency or medical service. It does not verify donor eligibility, identity, phone numbers, or blood availability in real time. A real deployment should add consent and privacy policy, OTP verification, rate limiting, audit logs, account deletion, stronger production security settings, and a verified hospital/medical workflow. Donors should follow medical staff guidance and applicable blood-donation eligibility rules.

## Production checklist
- Set `DEBUG=False` and a strong unique `SECRET_KEY`.
- Set `ALLOWED_HOSTS` to your deployed domain.
- Configure `CSRF_TRUSTED_ORIGINS` for your HTTPS domain if needed.
- Use HTTPS, secure cookies, backups, and a least-privilege database role.
- Consider using Supabase's Session Pooler for deployments that cannot connect to the direct database host.
