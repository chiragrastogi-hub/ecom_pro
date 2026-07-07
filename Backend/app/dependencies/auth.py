"""Authentication dependencies for protecting endpoints."""
from fastapi import Depends
from fastapi.security import OAuth2PasswordBearer
from sqlalchemy.orm import Session

from app.core.security import decode_token
from app.database.session import get_db
from app.models.models import User, UserRole
from app.repositories.repositories import UserRepository
from app.services.exceptions import ForbiddenError, UnauthorizedError

oauth2_scheme = OAuth2PasswordBearer(tokenUrl="/auth/token")


def get_current_user(
    token: str = Depends(oauth2_scheme), db: Session = Depends(get_db)
) -> User:
    """Resolve the authenticated user from a bearer access token."""
    payload = decode_token(token)
    if not payload or payload.get("type") != "access":
        raise UnauthorizedError("Could not validate credentials")
    user = UserRepository(db).get(int(payload["sub"]))
    if not user or not user.is_active:
        raise UnauthorizedError("User not found or inactive")
    return user


def require_admin(current_user: User = Depends(get_current_user)) -> User:
    """Ensure the authenticated user has the admin role."""
    if current_user.role != UserRole.ADMIN.value:
        raise ForbiddenError("Admin privileges required")
    return current_user
