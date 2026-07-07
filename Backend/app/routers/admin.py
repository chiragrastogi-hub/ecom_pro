"""Admin-only routes: statistics and order status management."""
from fastapi import APIRouter, Depends
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import require_admin
from app.models.models import User
from app.schemas.schemas import AdminOrderOut, AdminStats, OrderOut, OrderStatusUpdate
from app.services.order_service import OrderService

router = APIRouter(prefix="/admin", tags=["admin"])


@router.get("/stats", response_model=AdminStats)
def get_stats(
    _: User = Depends(require_admin), db: Session = Depends(get_db)
) -> AdminStats:
    return OrderService(db).admin_stats()


@router.get("/orders", response_model=list[AdminOrderOut])
def list_all_orders(
    _: User = Depends(require_admin), db: Session = Depends(get_db)
) -> list[AdminOrderOut]:
    orders = OrderService(db).list_all_orders()
    return [
        AdminOrderOut(
            **OrderOut.model_validate(o).model_dump(),
            customer_email=o.user.email,
            customer_name=o.user.full_name,
        )
        for o in orders
    ]


@router.patch("/orders/{order_id}/status", response_model=OrderOut)
def update_order_status(
    order_id: int,
    data: OrderStatusUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> OrderOut:
    return OrderService(db).update_status(order_id, data.status)
