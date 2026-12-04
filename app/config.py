"""Local configuration for the FastAPI application."""

import os
import secrets
import warnings

from dotenv import load_dotenv


load_dotenv()

JWT_ALGORITHM = "HS256"
JWT_ACCESS_TOKEN_MINUTES = 30
JWT_SECRET_KEY = os.getenv("JWT_SECRET_KEY")
if not JWT_SECRET_KEY:
    JWT_SECRET_KEY = secrets.token_urlsafe(48)
    warnings.warn(
        "JWT_SECRET_KEY is unset; using a temporary local key. Set it in .env "
        "to keep tokens valid across restarts.",
        RuntimeWarning,
        stacklevel=2,
    )
elif len(JWT_SECRET_KEY) < 32:
    raise RuntimeError("JWT_SECRET_KEY must contain at least 32 characters.")

CORS_ORIGINS = tuple(
    origin.strip()
    for origin in os.getenv(
        "CORS_ORIGINS", "http://localhost:5173,http://127.0.0.1:5173"
    ).split(",")
    if origin.strip()
)
