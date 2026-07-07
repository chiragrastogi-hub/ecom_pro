"""Authentication and user-account business logic."""
from sqlalchemy.orm import Session

from app.core.security import (
    create_access_token,
    create_refresh_token,
    decode_token,
    hash_password,
    verify_password,
)
from app.models.models import User, UserRole
from app.repositories.repositories import UserRepository
from app.schemas.schemas import ProfileUpdate, UserCreate
from app.services.exceptions import (
    ConflictError,
    NotFoundError,
    UnauthorizedError,
    ValidationError,
)


class AuthService:
    def __init__(self, db: Session) -> None:
        self.users = UserRepository(db)

    def register(self, data: UserCreate) -> User:
        if self.users.get_by_email(data.email):
            raise ConflictError("Email already registered")
        if self.users.get_by_username(data.username):
            raise ConflictError("Username already taken")
        user = User(
            username=data.username,
            email=data.email,
            full_name=data.full_name,
            hashed_password=hash_password(data.password),
            role=UserRole.CUSTOMER.value,
        )
        return self.users.create(user)

    def authenticate(self, username_or_email: str, password: str) -> User:
        user = self.users.get_by_email(username_or_email) or self.users.get_by_username(
            username_or_email
        )
        if not user or not verify_password(password, user.hashed_password):
            raise UnauthorizedError("Invalid credentials")
        if not user.is_active:
            raise UnauthorizedError("Account is deactivated")
        return user

    @staticmethod
    def issue_tokens(user: User) -> tuple[str, str]:
        return create_access_token(user.id), create_refresh_token(user.id)

    def refresh(self, refresh_token: str) -> str:
        payload = decode_token(refresh_token)
        if not payload or payload.get("type") != "refresh":
            raise UnauthorizedError("Invalid refresh token")
        user = self.users.get(int(payload["sub"]))
        if not user or not user.is_active:
            raise UnauthorizedError("User not found or inactive")
        return create_access_token(user.id)

    def update_profile(self, user: User, data: ProfileUpdate) -> User:
        if data.email and data.email != user.email:
            if self.users.get_by_email(data.email):
                raise ConflictError("Email already in use")
            user.email = data.email
        if data.full_name is not None:
            user.full_name = data.full_name
        return self.users.save(user)

    def change_password(self, user: User, current: str, new: str) -> None:
        if not verify_password(current, user.hashed_password):
            raise ValidationError("Current password is incorrect")
        user.hashed_password = hash_password(new)
        self.users.save(user)

    def get_user(self, user_id: int) -> User:
        user = self.users.get(user_id)
        if not user:
            raise NotFoundError("User not found")
        return user
