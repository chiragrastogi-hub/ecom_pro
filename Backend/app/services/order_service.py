"""Checkout, order and admin-stats business logic."""
import uuid

from sqlalchemy.orm import Session

from app.models.models import Coupon, CouponType, Order, OrderItem, OrderStatus
from app.repositories.repositories import (
    CartRepository,
    CouponRepository,
    OrderRepository,
    ProductRepository,
    UserRepository,
)
from app.schemas.schemas import CheckoutRequest
from app.services.cart_service import compute_totals
from app.services.exceptions import ForbiddenError, NotFoundError, ValidationError

VALID_STATUSES = {s.value for s in OrderStatus}


def _apply_coupon(subtotal: float, coupon: Coupon | None) -> float:
    if not coupon:
        return 0.0
    if coupon.discount_type == CouponType.PERCENT.value:
        return round(subtotal * (coupon.amount / 100.0), 2)
    return round(min(coupon.amount, subtotal), 2)


class OrderService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.orders = OrderRepository(db)
        self.cart = CartRepository(db)
        self.products = ProductRepository(db)
        self.coupons = CouponRepository(db)
        self.users = UserRepository(db)

    def checkout(self, user_id: int, data: CheckoutRequest) -> Order:
        items = self.cart.list(user_id)
        if not items:
            raise ValidationError("Cart is empty")

        # Validate stock before making any changes.
        for item in items:
            if item.quantity > item.product.stock:
                raise ValidationError(
                    f"Insufficient stock for '{item.product.title}'"
                )

        totals = compute_totals(items)
        coupon = None
        if data.coupon_code:
            coupon = self.coupons.get_active(data.coupon_code)
            if not coupon:
                raise ValidationError("Invalid or expired coupon")
        discount = _apply_coupon(totals["subtotal"], coupon)
        total = round(totals["subtotal"] + totals["tax"] + totals["shipping"] - discount, 2)

        order = Order(
            order_number=f"ORD-{uuid.uuid4().hex[:10].upper()}",
            user_id=user_id,
            status=OrderStatus.PENDING.value,
            subtotal=totals["subtotal"],
            tax=totals["tax"],
            shipping=totals["shipping"],
            discount=discount,
            total=max(total, 0.0),
            coupon_code=coupon.code if coupon else None,
            shipping_address=data.shipping_address,
        )
        for item in items:
            order.items.append(
                OrderItem(
                    product_id=item.product_id,
                    product_title=item.product.title,
                    price=item.product.price,
                    quantity=item.quantity,
                )
            )
            # Deduct stock (mock payment assumed successful).
            item.product.stock -= item.quantity
            self.db.add(item.product)

        self.db.add(order)
        # Clear the cart.
        for item in items:
            self.db.delete(item)
        self.db.commit()
        self.db.refresh(order)
        return order

    def list_orders(self, user_id: int) -> list[Order]:
        return self.orders.list_for_user(user_id)

    def list_all_orders(self) -> list[Order]:
        return self.orders.list_all()

    def get_order(self, order_id: int, user_id: int, is_admin: bool) -> Order:
        order = self.orders.get(order_id)
        if not order:
            raise NotFoundError("Order not found")
        if not is_admin and order.user_id != user_id:
            raise ForbiddenError("Not allowed to view this order")
        return order

    def cancel_order(self, order_id: int, user_id: int) -> Order:
        order = self.get_order(order_id, user_id, is_admin=False)
        if order.status != OrderStatus.PENDING.value:
            raise ValidationError("Only pending orders can be cancelled")
        order.status = OrderStatus.CANCELLED.value
        # Restore stock.
        for item in order.items:
            product = self.products.get(item.product_id)
            if product:
                product.stock += item.quantity
                self.db.add(product)
        return self.orders.save(order)

    def update_status(self, order_id: int, status: str) -> Order:
        if status not in VALID_STATUSES:
            raise ValidationError(f"Invalid status. Allowed: {', '.join(sorted(VALID_STATUSES))}")
        order = self.orders.get(order_id)
        if not order:
            raise NotFoundError("Order not found")
        order.status = status
        return self.orders.save(order)

    def admin_stats(self) -> dict:
        return {
            "total_users": self.users.count(),
            "total_products": self.products.count(),
            "total_orders": self.orders.count(),
            "total_revenue": round(self.orders.total_revenue(), 2),
            "low_stock_products": self.products.low_stock(),
        }
