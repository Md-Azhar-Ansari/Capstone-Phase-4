"""Bearer-token dependencies that reload the active user on each request."""

from typing import Annotated

from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jwt.exceptions import PyJWTError
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.db.database import get_session
from app.db.models import UserRow
from app.security import decode_access_token


bearer_scheme = HTTPBearer(auto_error=False)
SessionDep = Annotated[Session, Depends(get_session, scope="function")]
CredentialsDep = Annotated[
    HTTPAuthorizationCredentials | None,
    Depends(bearer_scheme),
]


def _unauthorized() -> HTTPException:
    return HTTPException(
        status_code=status.HTTP_401_UNAUTHORIZED,
        detail="Authentication required",
        headers={"WWW-Authenticate": "Bearer"},
    )


def get_current_user(credentials: CredentialsDep, session: SessionDep) -> UserRow:
    if credentials is None or credentials.scheme.lower() != "bearer":
        raise _unauthorized()

    try:
        claims = decode_access_token(credentials.credentials)
    except PyJWTError:
        raise _unauthorized() from None

    username = claims.get("sub")
    if not isinstance(username, str) or not username:
        raise _unauthorized()

    user = session.scalar(select(UserRow).where(UserRow.username == username))
    if user is None or not user.is_active:
        raise _unauthorized()
    return user


CurrentUser = Annotated[UserRow, Depends(get_current_user)]


def require_admin(current_user: CurrentUser) -> UserRow:
    if current_user.role != "admin":
        raise HTTPException(
            status_code=status.HTTP_403_FORBIDDEN,
            detail="Administrator access is required",
        )
    return current_user


AdminUser = Annotated[UserRow, Depends(require_admin)]
