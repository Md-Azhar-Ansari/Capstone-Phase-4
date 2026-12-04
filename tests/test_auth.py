from datetime import timedelta

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from app.db import database
from app.db.models import UserRow
from app.main import app
from app.security import create_access_token, hash_password


ADMIN_PASSWORD = "Admin-demo-password-4982!"
VIEWER_PASSWORD = "Viewer-demo-password-9274!"


@pytest.fixture
def auth_client(override_session):
    with TestClient(app) as client:
        yield client


@pytest.fixture
def demo_users(override_session):
    with database.SessionLocal.begin() as session:
        admin = UserRow(
            username="admin",
            hashed_password=hash_password(ADMIN_PASSWORD),
            role="admin",
            is_active=True,
        )
        viewer = UserRow(
            username="viewer",
            hashed_password=hash_password(VIEWER_PASSWORD),
            role="viewer",
            is_active=True,
        )
        session.add_all([admin, viewer])


def login(client: TestClient, username: str, password: str) -> str:
    response = client.post("/auth/login", json={"username": username, "password": password})
    assert response.status_code == 200
    return response.json()["access_token"]


def test_public_health_login_and_docs(auth_client):
    assert auth_client.get("/health").status_code == 200
    assert auth_client.get("/docs").status_code == 200
    assert auth_client.get("/openapi.json").status_code == 200
    assert auth_client.post("/auth/login", json={"username": "missing", "password": "not-a-real-password"}).status_code == 401


def test_protected_reads_require_a_bearer_token(auth_client):
    protected_paths = (
        "/devices",
        "/devices/summary",
        "/devices/RTR-101",
        "/devices/RTR-101/probe",
        "/alerts",
    )
    for path in protected_paths:
        response = auth_client.get(path)
        assert response.status_code == 401
        assert response.headers["WWW-Authenticate"] == "Bearer"
        assert response.json() == {"detail": "Authentication required"}


def test_login_profile_and_password_hash_are_safe(auth_client, demo_users):
    token = login(auth_client, "admin", ADMIN_PASSWORD)
    response = auth_client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert response.status_code == 200
    profile = response.json()
    assert profile["username"] == "admin"
    assert profile["role"] == "admin"
    assert profile["is_active"] is True
    assert "hashed_password" not in profile
    assert "password" not in profile


def test_invalid_credentials_and_malformed_password_hash_are_generic(auth_client, demo_users):
    wrong_password = auth_client.post(
        "/auth/login", json={"username": "admin", "password": "wrong-password"}
    )
    unknown_user = auth_client.post(
        "/auth/login", json={"username": "missing", "password": "wrong-password"}
    )
    assert wrong_password.status_code == unknown_user.status_code == 401
    assert wrong_password.json() == unknown_user.json()
    assert wrong_password.headers["WWW-Authenticate"] == "Bearer"
    assert "wrong-password" not in wrong_password.text

    with database.SessionLocal.begin() as session:
        admin = session.scalar(select(UserRow).where(UserRow.username == "admin"))
        admin.hashed_password = "not-a-real-hash"
    malformed = auth_client.post(
        "/auth/login", json={"username": "admin", "password": "anything"}
    )
    assert malformed.status_code == 401
    assert malformed.json() == wrong_password.json()


def test_expired_and_tampered_tokens_are_rejected(auth_client, demo_users):
    expired = create_access_token("admin", expires_delta=timedelta(seconds=-1))
    tampered = create_access_token("admin")[:-1] + "x"
    for token in (expired, tampered):
        response = auth_client.get("/auth/me", headers={"Authorization": f"Bearer {token}"})
        assert response.status_code == 401
        assert response.headers["WWW-Authenticate"] == "Bearer"


def test_inactive_or_deleted_user_invalidates_an_existing_token(auth_client, demo_users):
    token = login(auth_client, "viewer", VIEWER_PASSWORD)
    headers = {"Authorization": f"Bearer {token}"}

    with database.SessionLocal.begin() as session:
        viewer = session.scalar(select(UserRow).where(UserRow.username == "viewer"))
        viewer.is_active = False
    assert auth_client.get("/auth/me", headers=headers).status_code == 401

    with database.SessionLocal.begin() as session:
        viewer = session.scalar(select(UserRow).where(UserRow.username == "viewer"))
        session.delete(viewer)
    assert auth_client.get("/auth/me", headers=headers).status_code == 401


def test_role_changes_take_effect_for_an_existing_token(auth_client, demo_users):
    token = login(auth_client, "admin", ADMIN_PASSWORD)
    headers = {"Authorization": f"Bearer {token}"}
    with database.SessionLocal.begin() as session:
        admin = session.scalar(select(UserRow).where(UserRow.username == "admin"))
        admin.role = "viewer"
    response = auth_client.post("/devices", json={
        "device_id": "RTR-902",
        "name": "Lab Router",
        "device_type": "router",
        "ip_address": "192.168.90.2",
    }, headers=headers)
    assert response.status_code == 403


def test_admin_can_write_and_viewer_can_only_read(auth_client, demo_users):
    admin_token = login(auth_client, "admin", ADMIN_PASSWORD)
    viewer_token = login(auth_client, "viewer", VIEWER_PASSWORD)
    admin = {"Authorization": f"Bearer {admin_token}"}
    viewer = {"Authorization": f"Bearer {viewer_token}"}
    device = {
        "device_id": "RTR-901",
        "name": "Lab Router",
        "device_type": "router",
        "ip_address": "192.168.90.1",
        "status": "online",
    }

    assert auth_client.get("/devices", headers=viewer).status_code == 200
    assert auth_client.post("/devices", json=device, headers=viewer).status_code == 403
    assert auth_client.put("/devices/RTR-901", json=device, headers=viewer).status_code == 403
    created = auth_client.post("/devices", json=device, headers=admin)
    assert created.status_code == 201
    assert auth_client.patch(
        "/devices/RTR-901/status", json={"status": "offline"}, headers=viewer
    ).status_code == 403
    assert auth_client.patch(
        "/devices/RTR-901/status", json={"status": "offline"}, headers=admin
    ).status_code == 200


def test_security_headers_and_restricted_cors(auth_client):
    response = auth_client.get("/health", headers={"Origin": "http://localhost:5173"})
    assert response.headers["X-Content-Type-Options"] == "nosniff"
    assert response.headers["X-Frame-Options"] == "DENY"
    assert response.headers["Referrer-Policy"] == "strict-origin-when-cross-origin"
    assert response.headers["Access-Control-Allow-Origin"] == "http://localhost:5173"

    preflight = auth_client.options("/devices", headers={
        "Origin": "http://localhost:5173",
        "Access-Control-Request-Method": "POST",
        "Access-Control-Request-Headers": "authorization,content-type",
    })
    assert preflight.status_code == 200
    assert "authorization" in preflight.headers["Access-Control-Allow-Headers"].lower()

    denied = auth_client.get("/health", headers={"Origin": "https://untrusted.example"})
    assert "Access-Control-Allow-Origin" not in denied.headers
