"""Wishlist routes (all protected)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import WishlistItemCreate, WishlistItemOut
from app.services.cart_service import WishlistService

router = APIRouter(prefix="/wishlist", tags=["wishlist"])


@router.get("", response_model=list[WishlistItemOut])
def get_wishlist(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[WishlistItemOut]:
    return WishlistService(db).list(current_user.id)


@router.post("", response_model=list[WishlistItemOut])
def add_to_wishlist(
    data: WishlistItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WishlistItemOut]:
    return WishlistService(db).add(current_user.id, data.product_id)


@router.delete("/{product_id}", response_model=list[WishlistItemOut])
def remove_from_wishlist(
    product_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> list[WishlistItemOut]:
    return WishlistService(db).remove(current_user.id, product_id)
