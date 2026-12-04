from sqlalchemy import select

from app.db import database
from app.db.models import UserRow
from scripts.seed_users import seed_users


def test_user_seed_is_idempotent_and_does_not_store_plaintext_passwords(override_session):
    passwords = {
        "DEMO_ADMIN_PASSWORD": "Admin-demo-password-4982!",
        "DEMO_VIEWER_PASSWORD": "Viewer-demo-password-9274!",
    }

    with database.SessionLocal.begin() as session:
        assert seed_users(session, passwords) == (2, 0)
    with database.SessionLocal.begin() as session:
        assert seed_users(session, passwords) == (0, 2)
        users = session.scalars(select(UserRow).order_by(UserRow.username)).all()
        user_details = [
            (user.username, user.role, user.is_active, user.hashed_password)
            for user in users
        ]

    assert [(username, role, is_active) for username, role, is_active, _ in user_details] == [
        ("admin", "admin", True),
        ("viewer", "viewer", True),
    ]
    assert all(hashed_password not in passwords.values() for _, _, _, hashed_password in user_details)
    assert all(hashed_password.startswith("$argon2") for _, _, _, hashed_password in user_details)
