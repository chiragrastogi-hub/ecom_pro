"""Order and checkout routes."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user
from app.models.models import User
from app.schemas.schemas import CheckoutRequest, OrderOut
from app.services.order_service import OrderService

router = APIRouter(prefix="/orders", tags=["orders"])


@router.post("", response_model=OrderOut, status_code=status.HTTP_201_CREATED)
def checkout(
    data: CheckoutRequest,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderOut:
    return OrderService(db).checkout(current_user.id, data)


@router.get("", response_model=list[OrderOut])
def list_orders(
    current_user: User = Depends(get_current_user), db: Session = Depends(get_db)
) -> list[OrderOut]:
    return OrderService(db).list_orders(current_user.id)


@router.get("/{order_id}", response_model=OrderOut)
def get_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderOut:
    is_admin = current_user.role == "admin"
    return OrderService(db).get_order(order_id, current_user.id, is_admin)


@router.patch("/{order_id}/cancel", response_model=OrderOut)
def cancel_order(
    order_id: int,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> OrderOut:
    return OrderService(db).cancel_order(order_id, current_user.id)
