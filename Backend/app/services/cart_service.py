"""Cart and wishlist business logic, including total calculations."""
from __future__ import annotations

from sqlalchemy.orm import Session

from app.models.models import CartItem, WishlistItem
from app.repositories.repositories import (
    CartRepository,
    ProductRepository,
    WishlistRepository,
)
from app.services.exceptions import NotFoundError, ValidationError

TAX_RATE = 0.10
FREE_SHIPPING_THRESHOLD = 100.0
SHIPPING_FLAT = 10.0


def compute_totals(items: list[CartItem]) -> dict[str, float]:
    """Compute subtotal, tax, shipping and grand total for cart items."""
    subtotal = sum(item.product.price * item.quantity for item in items)
    tax = round(subtotal * TAX_RATE, 2)
    shipping = 0.0 if subtotal == 0 or subtotal >= FREE_SHIPPING_THRESHOLD else SHIPPING_FLAT
    total = round(subtotal + tax + shipping, 2)
    return {
        "subtotal": round(subtotal, 2),
        "tax": tax,
        "shipping": shipping,
        "total": total,
    }


class CartService:
    def __init__(self, db: Session) -> None:
        self.cart = CartRepository(db)
        self.products = ProductRepository(db)

    def list(self, user_id: int) -> list[CartItem]:
        return self.cart.list(user_id)

    def add(self, user_id: int, product_id: int, quantity: int) -> list[CartItem]:
        product = self.products.get(product_id)
        if not product:
            raise NotFoundError("Product not found")
        existing = self.cart.get(user_id, product_id)
        desired = quantity + (existing.quantity if existing else 0)
        if desired > product.stock:
            raise ValidationError(f"Only {product.stock} unit(s) in stock")
        if existing:
            existing.quantity = desired
            self.cart.save(existing)
        else:
            self.cart.add(CartItem(user_id=user_id, product_id=product_id, quantity=quantity))
        return self.cart.list(user_id)

    def update(self, user_id: int, item_id: int, quantity: int) -> list[CartItem]:
        item = self.cart.get_by_id(user_id, item_id)
        if not item:
            raise NotFoundError("Cart item not found")
        if quantity > item.product.stock:
            raise ValidationError(f"Only {item.product.stock} unit(s) in stock")
        item.quantity = quantity
        self.cart.save(item)
        return self.cart.list(user_id)

    def remove(self, user_id: int, item_id: int) -> list[CartItem]:
        item = self.cart.get_by_id(user_id, item_id)
        if not item:
            raise NotFoundError("Cart item not found")
        self.cart.delete(item)
        return self.cart.list(user_id)

    def clear(self, user_id: int) -> None:
        self.cart.clear(user_id)


class WishlistService:
    def __init__(self, db: Session) -> None:
        self.wishlist = WishlistRepository(db)
        self.products = ProductRepository(db)

    def list(self, user_id: int) -> list[WishlistItem]:
        return self.wishlist.list(user_id)

    def add(self, user_id: int, product_id: int) -> list[WishlistItem]:
        if not self.products.get(product_id):
            raise NotFoundError("Product not found")
        if not self.wishlist.get(user_id, product_id):
            self.wishlist.add(WishlistItem(user_id=user_id, product_id=product_id))
        return self.wishlist.list(user_id)

    def remove(self, user_id: int, product_id: int) -> list[WishlistItem]:
        item = self.wishlist.get(user_id, product_id)
        if not item:
            raise NotFoundError("Wishlist item not found")
        self.wishlist.delete(item)
        return self.wishlist.list(user_id)
