"""Shopping cart routes (all protected)."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import (
    CartItemCreate,
    CartItemOut,
    CartItemUpdate,
    CartSummary,
    Message,
)
from app.services.cart_service import CartService, compute_totals

router = APIRouter(prefix="/cart", tags=["cart"])


def _summary(items) -> CartSummary:
    totals = compute_totals(items)
    return CartSummary(items=[CartItemOut.model_validate(i) for i in items], **totals)


@router.get("", response_model=CartSummary)
def get_cart(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> CartSummary:
    return _summary(CartService(db).list(current_user.id))


@router.post("", response_model=CartSummary)
def add_to_cart(
    data: CartItemCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartSummary:
    items = CartService(db).add(current_user.id, data.product_id, data.quantity)
    return _summary(items)


@router.put("/{item_id}", response_model=CartSummary)
def update_cart_item(
    item_id: int,
    data: CartItemUpdate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartSummary:
    items = CartService(db).update(current_user.id, item_id, data.quantity)
    return _summary(items)


@router.delete("/{item_id}", response_model=CartSummary)
def remove_cart_item(
    item_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> CartSummary:
    items = CartService(db).remove(current_user.id, item_id)
    return _summary(items)


@router.delete("", response_model=Message)
def clear_cart(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> Message:
    CartService(db).clear(current_user.id)
    return Message(detail="Cart cleared")
