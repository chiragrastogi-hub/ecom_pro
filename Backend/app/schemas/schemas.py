"""Pydantic v2 schemas for request validation and response serialization."""
from datetime import datetime

from pydantic import BaseModel, ConfigDict, EmailStr, Field, field_validator

ORM = ConfigDict(from_attributes=True)


# ---------------------------------------------------------------------------
# Auth / Users
# ---------------------------------------------------------------------------
class UserBase(BaseModel):
    username: str = Field(min_length=3, max_length=50)
    email: EmailStr
    full_name: str | None = Field(default=None, max_length=120)


class UserCreate(UserBase):
    password: str = Field(min_length=8, max_length=128)

    @field_validator("password")
    @classmethod
    def password_strength(cls, v: str) -> str:
        if not any(c.isupper() for c in v):
            raise ValueError("Password must contain an uppercase letter")
        if not any(c.isdigit() for c in v):
            raise ValueError("Password must contain a digit")
        return v


class UserOut(UserBase):
    model_config = ORM
    id: int
    role: str
    is_active: bool
    created_at: datetime


class ProfileUpdate(BaseModel):
    full_name: str | None = Field(default=None, max_length=120)
    email: EmailStr | None = None


class PasswordChange(BaseModel):
    current_password: str
    new_password: str = Field(min_length=8, max_length=128)


class Token(BaseModel):
    access_token: str
    refresh_token: str
    token_type: str = "bearer"
    user: UserOut


class RefreshRequest(BaseModel):
    refresh_token: str


class AccessToken(BaseModel):
    access_token: str
    token_type: str = "bearer"


# ---------------------------------------------------------------------------
# Categories
# ---------------------------------------------------------------------------
class CategoryBase(BaseModel):
    name: str = Field(min_length=1, max_length=100)
    description: str | None = None


class CategoryCreate(CategoryBase):
    pass


class CategoryOut(CategoryBase):
    model_config = ORM
    id: int
    slug: str


# ---------------------------------------------------------------------------
# Products
# ---------------------------------------------------------------------------
class ProductImageOut(BaseModel):
    model_config = ORM
    id: int
    url: str


class ProductBase(BaseModel):
    title: str = Field(min_length=1, max_length=200)
    description: str = ""
    price: float = Field(gt=0)
    image_url: str = ""
    stock: int = Field(ge=0)
    brand: str | None = None
    category_id: int | None = None


class ProductCreate(ProductBase):
    pass


class ProductUpdate(BaseModel):
    title: str | None = Field(default=None, max_length=200)
    description: str | None = None
    price: float | None = Field(default=None, gt=0)
    image_url: str | None = None
    stock: int | None = Field(default=None, ge=0)
    brand: str | None = None
    category_id: int | None = None


class ProductOut(ProductBase):
    model_config = ORM
    id: int
    rating: float
    review_count: int
    created_at: datetime
    category: CategoryOut | None = None
    images: list[ProductImageOut] = []


class ProductList(BaseModel):
    items: list[ProductOut]
    total: int
    page: int
    page_size: int
    pages: int


# ---------------------------------------------------------------------------
# Reviews
# ---------------------------------------------------------------------------
class ReviewCreate(BaseModel):
    rating: int = Field(ge=1, le=5)
    comment: str = Field(default="", max_length=2000)


class ReviewOut(BaseModel):
    model_config = ORM
    id: int
    user_id: int
    product_id: int
    rating: int
    comment: str
    created_at: datetime


# ---------------------------------------------------------------------------
# Cart
# ---------------------------------------------------------------------------
class CartItemCreate(BaseModel):
    product_id: int
    quantity: int = Field(default=1, ge=1)


class CartItemUpdate(BaseModel):
    quantity: int = Field(ge=1)


class CartItemOut(BaseModel):
    model_config = ORM
    id: int
    product_id: int
    quantity: int
    product: ProductOut


class CartSummary(BaseModel):
    items: list[CartItemOut]
    subtotal: float
    tax: float
    shipping: float
    total: float


# ---------------------------------------------------------------------------
# Wishlist
# ---------------------------------------------------------------------------
class WishlistItemCreate(BaseModel):
    product_id: int


class WishlistItemOut(BaseModel):
    model_config = ORM
    id: int
    product_id: int
    product: ProductOut


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------
class CheckoutRequest(BaseModel):
    coupon_code: str | None = None
    shipping_address: str | None = None


class OrderItemOut(BaseModel):
    model_config = ORM
    id: int
    product_id: int
    product_title: str
    price: float
    quantity: int


class OrderOut(BaseModel):
    model_config = ORM
    id: int
    order_number: str
    status: str
    subtotal: float
    tax: float
    shipping: float
    discount: float
    total: float
    coupon_code: str | None
    shipping_address: str | None
    created_at: datetime
    items: list[OrderItemOut]


class OrderStatusUpdate(BaseModel):
    status: str


class AdminOrderOut(OrderOut):
    customer_email: str
    customer_name: str | None = None


# ---------------------------------------------------------------------------
# Admin
# ---------------------------------------------------------------------------
class AdminStats(BaseModel):
    total_users: int
    total_products: int
    total_orders: int
    total_revenue: float
    low_stock_products: list[ProductOut]


class Message(BaseModel):
    detail: str
