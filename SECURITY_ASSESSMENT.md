# NetPulse Security Assessment

This assessment covers the FastAPI application in `app/` and its dedicated React client in `fastapi_frontend/` for the local secure-coding lab. The separate `frontend/` client remains paired with Django. This is a code review, not an independent security audit.

## Findings and current controls

| Area | Finding | Current control or required action |
| --- | --- | --- |
| Authentication | The original FastAPI data routes were public. | Bearer JWT authentication now protects device, alert, summary, and probe reads. Health, login, and local API documentation remain public. Verification is pending the test run. |
| Authorization | The original API had no user roles. | Admin-only dependencies protect device registration and status changes. Viewer rights are resolved from the current database row on each request. |
| Password storage | The original app had no user accounts. | Demo passwords are stored with Argon2 hashes. Unknown users and malformed stored hashes take a dummy verification path. Passwords are absent from response schemas. |
| Token handling | The original app had no token handling. | Tokens use HS256 with a fixed configured algorithm and required `sub`, `iat`, and `exp` claims. Access tokens expire after 30 minutes. The API rejects invalid, expired, inactive-user, and deleted-user tokens. |
| Input validation | Device models previously accepted unbounded labels and arbitrary IDs. | Pydantic limits IDs and names, restricts IDs to safe characters, validates IPv4 addresses, and restricts device type and status to enumerated values. Login passwords use `SecretStr` so validation output does not reveal their value. |
| SQL queries | Device and user lookups use SQLAlchemy expressions. | ORM-bound values are parameterized. Continue using the ORM rather than building SQL strings from request values. |
| XSS | React renders device names and alert text through normal JSX interpolation. | React escapes text by default. No raw HTML rendering is used in the current application source. Review any future rich-text or HTML rendering separately. |
| Error handling | Detailed exception contents can disclose internal data if returned to clients. | Invalid credentials and bearer tokens receive generic 401 responses; viewers receive 403; unexpected exceptions return a generic 500. Request bodies and query strings are not logged. |
| Logging | Request and device identifiers can contain user-controlled data. | Application logs use safe route templates and redact top-level sensitive fields. Unsafe device IDs are masked in business events. Run Uvicorn with `--no-access-log`; its separate access logger is not processed by the application redactor. |
| Secrets | Signing keys and demo passwords must not be committed. | `.env` is ignored by Git; `.env.example` contains no secrets. A random temporary signing key is generated if `JWT_SECRET_KEY` is absent, but it changes at restart. Set a persistent local key in `.env`. |
| CORS | Cross-origin policy was not configured in the original FastAPI app. | CORS is limited to configured origins and the methods and headers used by this client. Local defaults allow only ports 5173 on localhost and 127.0.0.1. |
| Security headers | The original API did not set the lab’s requested browser headers. | Responses set `X-Content-Type-Options`, `X-Frame-Options`, and `Referrer-Policy`. |
| Data preservation | The existing SQLite file may contain learner devices and alerts. | Startup uses `Base.metadata.create_all()` to add the users table without dropping existing tables. Back up `netpulse.db` before starting if its contents matter. |
| Seed accounts | Persistent demo users must be reproducible without replacing existing credentials. | `scripts.seed_users` creates missing admin and viewer accounts from local environment variables, skips existing accounts, and prints counts only. |

## Verification status

The complete backend suite passes: **60 passed**. The tests cover authentication, authorization, token expiry and tampering, account state changes, seed idempotency, security headers, CORS, input validation, and preservation of existing device and alert rows. The only warning is Starlette’s notice that its test client currently uses `httpx` through a deprecated integration. The FastAPI React production build and `npm run lint` also pass. Browser-based manual login and responsive-layout checks remain to be completed locally with the seeded demo accounts.

## Remaining limits

- Local HTTP is used; deployment requires HTTPS and managed secret storage.
- There are no MFA, password-reset, refresh-token, or login-rate-limit flows.
- The React token exists in JavaScript memory until logout, expiry, or page refresh. It is not written to local storage or cookies.
- The demo seed accounts are intended only for local practice. Change their passwords through local `.env` values before seeding an empty database, and never publish those values.
- This review does not evaluate the operating system, network exposure, dependency vulnerabilities, or production deployment configuration.
