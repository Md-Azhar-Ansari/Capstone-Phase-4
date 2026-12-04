"""Login and current-user endpoints."""

from fastapi import APIRouter, Depends, HTTPException, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.auth import CurrentUser
from app.db.database import get_session
from app.db.models import UserRow
from app.models import LoginRequest, TokenResponse, UserResponse
from app.security import create_access_token, verify_password


router = APIRouter(prefix="/auth", tags=["authentication"])


@router.post("/login", response_model=TokenResponse)
def login(
    credentials: LoginRequest,
    session: Session = Depends(get_session, scope="function"),
) -> TokenResponse:
    username = credentials.username.strip()
    user = session.scalar(select(UserRow).where(UserRow.username == username))
    candidate_hash = user.hashed_password if user is not None else None
    valid_password = verify_password(
        credentials.password.get_secret_value(), candidate_hash or "invalid-hash"
    )
    if user is None or not user.is_active or not valid_password:
        raise HTTPException(
            status_code=status.HTTP_401_UNAUTHORIZED,
            detail="Invalid username or password",
            headers={"WWW-Authenticate": "Bearer"},
        )

    return TokenResponse(access_token=create_access_token(user.username))


@router.get("/me", response_model=UserResponse)
def get_profile(current_user: CurrentUser) -> UserRow:
    return current_user
