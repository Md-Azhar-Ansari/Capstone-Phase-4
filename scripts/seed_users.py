"""Create the local demo administrator and viewer without overwriting users."""

import os

from dotenv import load_dotenv
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db import database, models
from app.db.models import UserRow
from app.security import hash_password


DEMO_USERS = (("admin", "DEMO_ADMIN_PASSWORD", "admin"),
              ("viewer", "DEMO_VIEWER_PASSWORD", "viewer"))
MIN_PASSWORD_LENGTH = 12


def seed_users(session: Session, passwords: dict[str, str]) -> tuple[int, int]:
    created = 0
    existing = 0

    for username, password_key, role in DEMO_USERS:
        password = passwords[password_key]
        user = session.scalar(select(UserRow).where(UserRow.username == username))
        if user is not None:
            existing += 1
            continue

        session.add(
            UserRow(
                username=username,
                hashed_password=hash_password(password),
                role=role,
                is_active=True,
            )
        )
        created += 1

    session.flush()
    return created, existing


def main() -> None:
    load_dotenv()
    passwords = {
        key: os.getenv(key, "")
        for _, key, _ in DEMO_USERS
    }
    missing = [key for key, value in passwords.items() if not value]
    if missing:
        raise SystemExit("Set DEMO_ADMIN_PASSWORD and DEMO_VIEWER_PASSWORD in .env first.")
    if any(len(value) < MIN_PASSWORD_LENGTH for value in passwords.values()):
        raise SystemExit("Demo passwords must each be at least 12 characters long.")

    database.initialize_schema()
    with database.SessionLocal.begin() as session:
        created, existing = seed_users(session, passwords)

    print(f"Created: {created}")
    print(f"Existing: {existing}")


if __name__ == "__main__":
    main()
