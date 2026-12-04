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

## Validation

```bash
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
