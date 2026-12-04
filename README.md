<<<<<<< HEAD
# NetPulse Secure Coding Lab

This workspace pairs the FastAPI API in `app/` with the React dashboard in `fastapi_frontend/`. `frontend/` remains the Django dashboard client used by the separate `Capstone_project/`; it is unchanged by this JWT lab.

## Local setup

Use Python 3.11 or newer and Node.js with npm. From this directory:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
cp .env.example .env
```

Edit `.env` locally. Set `JWT_SECRET_KEY` to a newly generated value, and set distinct `DEMO_ADMIN_PASSWORD` and `DEMO_VIEWER_PASSWORD` values of at least 12 characters. Do not share or commit `.env`. To generate a key locally, run:

```bash
python -c "import secrets; print(secrets.token_urlsafe(48))"
```

Seed the demo accounts, then start the API:

```bash
python -m scripts.seed_users
python -m uvicorn app.main:app --reload --port 8001 --no-access-log
```

In a second terminal, start the React dashboard:

```bash
cd fastapi_frontend
npm ci
npm run dev
```

Open <http://127.0.0.1:5173/>. The Vite development proxy forwards API calls to FastAPI on port 8001. The app also exposes <http://127.0.0.1:8001/docs>, <http://127.0.0.1:8001/openapi.json>, and the public health check at <http://127.0.0.1:8001/health>.

If `JWT_SECRET_KEY` is empty or missing, the API creates a strong temporary key in memory and warns that tokens will become invalid after a restart. Set a persistent local key before using the demo accounts.

## Authentication and permissions

`POST /auth/login` accepts a JSON username and password and returns a 30-minute HS256 bearer token. `GET /auth/me` returns the current user’s safe profile. Passwords are stored as Argon2 hashes. The API reads the active account and role from SQLite on every protected request, so deactivation and role changes take effect immediately.

| Operation | Admin | Viewer | No valid token |
| --- | --- | --- | --- |
| Read devices, alerts, summaries, and simulated probes | Allowed | Allowed | 401 |
| Register or edit a device, or change its status | Allowed | 403 | 401 |

The React client keeps its token in memory only. Refreshing the page requires signing in again. The backend enforces every permission; hiding a button in React is not the security boundary.

The seed command creates the `admin` and `viewer` accounts if they do not exist. Re-running it leaves existing accounts and passwords unchanged. Store demo passwords only in the ignored local `.env` file. The app adds the `users` table with SQLAlchemy `create_all()` and preserves existing device and alert tables. Back up `netpulse.db` before starting if it contains data you need.

To add 30 demo devices to the local SQLite database, run `python -m scripts.seed_devices` from the project root. It skips existing names or IP addresses and can be safely rerun. Device IP addresses are unique; startup checks existing rows before adding the database constraint and reports any legacy conflicts without deleting data.

Use the terminal manager to inspect or update the same database:

```bash
python -m scripts.manage_devices list
python -m scripts.manage_devices edit DEVICE_ID --name "Updated device" --ip-address 192.168.60.99 --status offline
```

Replace `DEVICE_ID` with an ID shown by the `list` command. The edit command accepts `--new-id`, `--name`, `--device-type`, `--ip-address`, and `--status`; you can pass just the fields you want to change. The dashboard also has an admin-only Edit action.
=======
# NetPulse

The unified NetPulse uses Django for authentication, administration and the single SQLite inventory, and the React dashboard from the sibling `frontend` directory. The old FastAPI application remains available separately for reference; do not run it as the backend for the unified dashboard.

## Setup

From the repository root:

```bash
cd Capstone_project
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python manage.py migrate
```

Build the dashboard and start Django:

```bash
cd ../frontend
npm ci
npm run build
cd ../Capstone_project
python manage.py runserver 127.0.0.1:8085
```

Open <http://127.0.0.1:8085/> and select **Create an account**. On a fresh local development database with no accounts, the first account becomes the administrator. Later sign-ups are read-only; administrators can grant access through Django admin. If using the existing `.venv`, run `source .venv/bin/activate` from `Capstone_project` first. The Django server serves the built dashboard and API on the same origin. Rebuild the frontend after changing its source. Without a frontend build, the original Django overview is displayed.

The database and user accounts are not stored in Git. To continue using an existing Django database outside the repository, set `NETPULSE_DB_PATH` to its absolute path before running management commands or the server. Back up the database before applying migrations.

## URLs

- `/` - React dashboard with inventory, location, manual status updates and recent alerts
- `/overview/` and `/devices/` - original Django views
- `/admin/` - Django Admin CRUD and user management
- `/accounts/login/` - sign in; use the dashboard's sign-out button to end the session
- `/accounts/signup/` - register an account

All inventory views and API reads require a login. Only superusers can access Django admin. Other users can request device editing access from the dashboard. A superuser can approve or deny requests under **Access requests** in Django admin; approved editors can add and edit devices and update status but cannot access admin. Admins can revoke access using the same request list. New or changed device IDs use `LOCATION-TYPE-NUMBER`, for example `CHN-RTR-101`, with type codes `RTR`, `SW`, and `SRV`. IDs are checked case-insensitively. Existing IDs are preserved unless edited; if a structured ID's location or type changes, update its ID as well. Alert references follow an ID change. IP addresses must be unique IPv4 addresses. Offline alerts are created when a saved device changes from online to offline, including changes in admin. The probe is **simulated** and does not contact a device or update its status. Statuses are manual, not live monitoring or security scans.

Device names are ordinary labels and do not have to be unique. For IDs, Chennai, Bangalore/Bengaluru, Mumbai, Hyderabad, and Coimbatore use `CHN`, `BGL`, `MMB`, `HYD`, and `CBE`; other locations use their first three letters. Location codes for other cities may collide, so the complete ID must still be unique.

Existing installations may contain duplicate IP addresses. The dashboard identifies them and an administrator or approved editor can edit one device to resolve each conflict. Migration `0004` protects against new duplicate assignments in SQLite without changing existing records. After resolving all conflicts, run `python manage.py migrate` to apply migration `0005` and add a database-wide unique constraint. Migration `0005` cannot be applied until the existing duplicates are resolved; back up the database before migrating.

## Import the previous FastAPI database

Back up both databases first. With the Django virtual environment active and migrations applied, run from `Capstone_project`:

```bash
python manage.py import_netpulse ../netpulse.db --location "Unspecified"
```

The source is opened read-only. Existing device IDs are skipped, not overwritten; imported records get the supplied location. Invalid devices are skipped, and alerts are imported without duplicating identical events on repeated runs. Review conflicts and skipped records before relying on the combined inventory. The original databases are not deleted.

## Seed devices

```bash
python manage.py seed_devices
python manage.py seed_devices
```

The first run creates 15 demo devices. The second run reports zero new devices. Existing records are never overwritten.
>>>>>>> c0164bad8fea886ea239827fb0a8223b6696b777

## Validation

```bash
<<<<<<< HEAD
python -m pytest -q
cd frontend
npm run build
```

The counts in the learner handout are reference checkpoints; use the actual test and database counts from your workspace.

## Security notes and limits

FastAPI restricts CORS to the configured origins (localhost and 127.0.0.1 on port 5173 by default) and sends `X-Content-Type-Options: nosniff`, `X-Frame-Options: DENY`, and `Referrer-Policy: strict-origin-when-cross-origin`. Configure `CORS_ORIGINS` for a different local frontend origin.

Request logs omit bodies and query strings, redact top-level sensitive fields, and replace unsafe device IDs in business events. Uvicorn access logs are disabled in the run command because its access lines are separate from the application redactor.

This is a local learning app, not a production authentication service. It uses local HTTP and has no MFA, password reset, refresh tokens, login rate limiting, or production deployment configuration. Use HTTPS and managed secrets before deployment. See [SECURITY_ASSESSMENT.md](SECURITY_ASSESSMENT.md) for the control-by-control review.

## Existing demos

`python -m examples.async_probe_demo` compares sequential and concurrent simulated checks. `python -m examples.sqlite_crud_demo` demonstrates SQLite CRUD operations against a temporary database. Neither demo contacts network devices or changes the API database.
=======
python manage.py check
python manage.py makemigrations --check --dry-run
python manage.py test
cd ../frontend
npm run build
npm run lint
```

## Security and deployment

Local development defaults to Django debug mode with a development-only secret. Do not expose the development server to the internet: anyone able to reach it locally can claim the first administrator account. Automatic admin setup is disabled when debug is off; create a production administrator with `python manage.py createsuperuser` before accepting sign-ups. Public sign-ups create read-only accounts. For deployment, set `NETPULSE_DEBUG=0`, a strong random `NETPULSE_SECRET_KEY`, and comma-separated `NETPULSE_ALLOWED_HOSTS`. Set `NETPULSE_CSRF_TRUSTED_ORIGINS` to any trusted HTTPS origins when needed. Use HTTPS, a production ASGI/WSGI server and a properly configured reverse proxy; run `python manage.py collectstatic` and serve `staticfiles` at `/static/`. Review `python manage.py check --deploy`, backups, access control, account lockout/rate limiting, security updates, and monitoring before public deployment. This project has not undergone an independent security audit.
>>>>>>> c0164bad8fea886ea239827fb0a8223b6696b777
