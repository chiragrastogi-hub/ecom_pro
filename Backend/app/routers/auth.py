"""Authentication and account-management routes."""
from fastapi import APIRouter, Depends, status
from fastapi.security import OAuth2PasswordRequestForm
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import (
    AccessToken,
    Message,
    PasswordChange,
    ProfileUpdate,
    RefreshRequest,
    Token,
    UserCreate,
    UserOut,
)
from app.services.auth_service import AuthService

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/register", response_model=Token, status_code=status.HTTP_201_CREATED)
def register(data: UserCreate, db: Session = Depends(get_db)) -> Token:
    service = AuthService(db)
    user = service.register(data)
    access, refresh = service.issue_tokens(user)
    return Token(access_token=access, refresh_token=refresh, user=UserOut.model_validate(user))


@router.post("/token", response_model=Token)
def login(
    form_data: OAuth2PasswordRequestForm = Depends(), db: Session = Depends(get_db)
) -> Token:
    service = AuthService(db)
    user = service.authenticate(form_data.username, form_data.password)
    access, refresh = service.issue_tokens(user)
    return Token(access_token=access, refresh_token=refresh, user=UserOut.model_validate(user))


@router.post("/refresh", response_model=AccessToken)
def refresh_token(data: RefreshRequest, db: Session = Depends(get_db)) -> AccessToken:
    access = AuthService(db).refresh(data.refresh_token)
    return AccessToken(access_token=access)


@router.get("/me", response_model=UserOut)
def me(current_user: User = Depends(get_current_user)) -> User:
    return current_user


@router.put("/me", response_model=UserOut)
def update_me(
    data: ProfileUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> User:
    return AuthService(db).update_profile(current_user, data)


@router.post("/change-password", response_model=Message)
def change_password(
    data: PasswordChange,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> Message:
    AuthService(db).change_password(current_user, data.current_password, data.new_password)
    return Message(detail="Password updated successfully")
