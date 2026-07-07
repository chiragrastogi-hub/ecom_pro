"""Repository layer: all direct database access lives here."""
from sqlalchemy import func, select
from sqlalchemy.orm import Session, joinedload

from app.models.models import (
    CartItem,
    Category,
    Coupon,
    Order,
    Product,
    Review,
    User,
    WishlistItem,
)


class UserRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get(self, user_id: int) -> User | None:
        return self.db.get(User, user_id)

    def get_by_email(self, email: str) -> User | None:
        return self.db.scalar(select(User).where(User.email == email))

    def get_by_username(self, username: str) -> User | None:
        return self.db.scalar(select(User).where(User.username == username))

    def create(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def save(self, user: User) -> User:
        self.db.add(user)
        self.db.commit()
        self.db.refresh(user)
        return user

    def count(self) -> int:
        return self.db.scalar(select(func.count(User.id))) or 0


class CategoryRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self) -> list[Category]:
        return list(self.db.scalars(select(Category).order_by(Category.name)))

    def get(self, category_id: int) -> Category | None:
        return self.db.get(Category, category_id)

    def get_by_slug(self, slug: str) -> Category | None:
        return self.db.scalar(select(Category).where(Category.slug == slug))

    def create(self, category: Category) -> Category:
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def save(self, category: Category) -> Category:
        self.db.add(category)
        self.db.commit()
        self.db.refresh(category)
        return category

    def delete(self, category: Category) -> None:
        self.db.delete(category)
        self.db.commit()


class ProductRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def _base_query(self):
        return select(Product).options(
            joinedload(Product.category), joinedload(Product.images)
        )

    def get(self, product_id: int) -> Product | None:
        return self.db.scalar(self._base_query().where(Product.id == product_id))

    def search(
        self,
        *,
        search: str | None = None,
        category_id: int | None = None,
        min_price: float | None = None,
        max_price: float | None = None,
        in_stock: bool | None = None,
        sort: str | None = None,
        page: int = 1,
        page_size: int = 12,
    ) -> tuple[list[Product], int]:
        filters = []
        if search:
            filters.append(Product.title.ilike(f"%{search}%"))
        if category_id is not None:
            filters.append(Product.category_id == category_id)
        if min_price is not None:
            filters.append(Product.price >= min_price)
        if max_price is not None:
            filters.append(Product.price <= max_price)
        if in_stock:
            filters.append(Product.stock > 0)

        count_stmt = select(func.count(Product.id))
        if filters:
            count_stmt = count_stmt.where(*filters)
        total = self.db.scalar(count_stmt) or 0

        stmt = self._base_query()
        if filters:
            stmt = stmt.where(*filters)

        sort_map = {
            "newest": Product.created_at.desc(),
            "price_asc": Product.price.asc(),
            "price_desc": Product.price.desc(),
            "rating": Product.rating.desc(),
        }
        stmt = stmt.order_by(sort_map.get(sort or "newest", Product.created_at.desc()))
        stmt = stmt.offset((page - 1) * page_size).limit(page_size)

        items = list(self.db.scalars(stmt).unique())
        return items, total

    def create(self, product: Product) -> Product:
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def save(self, product: Product) -> Product:
        self.db.add(product)
        self.db.commit()
        self.db.refresh(product)
        return product

    def delete(self, product: Product) -> None:
        self.db.delete(product)
        self.db.commit()

    def count(self) -> int:
        return self.db.scalar(select(func.count(Product.id))) or 0

    def low_stock(self, threshold: int = 5) -> list[Product]:
        return list(
            self.db.scalars(
                self._base_query().where(Product.stock <= threshold).order_by(Product.stock)
            ).unique()
        )


class ReviewRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_product(self, product_id: int) -> list[Review]:
        return list(
            self.db.scalars(
                select(Review).where(Review.product_id == product_id).order_by(Review.created_at.desc())
            )
        )

    def get_user_review(self, user_id: int, product_id: int) -> Review | None:
        return self.db.scalar(
            select(Review).where(Review.user_id == user_id, Review.product_id == product_id)
        )

    def create(self, review: Review) -> Review:
        self.db.add(review)
        self.db.commit()
        self.db.refresh(review)
        return review

    def aggregate(self, product_id: int) -> tuple[float, int]:
        avg = self.db.scalar(
            select(func.avg(Review.rating)).where(Review.product_id == product_id)
        )
        count = self.db.scalar(
            select(func.count(Review.id)).where(Review.product_id == product_id)
        )
        return float(avg or 0.0), int(count or 0)


class CartRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, user_id: int) -> list[CartItem]:
        return list(
            self.db.scalars(
                select(CartItem)
                .options(joinedload(CartItem.product).joinedload(Product.category))
                .where(CartItem.user_id == user_id)
            ).unique()
        )

    def get(self, user_id: int, product_id: int) -> CartItem | None:
        return self.db.scalar(
            select(CartItem).where(
                CartItem.user_id == user_id, CartItem.product_id == product_id
            )
        )

    def get_by_id(self, user_id: int, item_id: int) -> CartItem | None:
        return self.db.scalar(
            select(CartItem).where(CartItem.id == item_id, CartItem.user_id == user_id)
        )

    def add(self, item: CartItem) -> CartItem:
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def save(self, item: CartItem) -> CartItem:
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item: CartItem) -> None:
        self.db.delete(item)
        self.db.commit()

    def clear(self, user_id: int) -> None:
        for item in self.list(user_id):
            self.db.delete(item)
        self.db.commit()


class WishlistRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list(self, user_id: int) -> list[WishlistItem]:
        return list(
            self.db.scalars(
                select(WishlistItem)
                .options(joinedload(WishlistItem.product).joinedload(Product.category))
                .where(WishlistItem.user_id == user_id)
            ).unique()
        )

    def get(self, user_id: int, product_id: int) -> WishlistItem | None:
        return self.db.scalar(
            select(WishlistItem).where(
                WishlistItem.user_id == user_id, WishlistItem.product_id == product_id
            )
        )

    def add(self, item: WishlistItem) -> WishlistItem:
        self.db.add(item)
        self.db.commit()
        self.db.refresh(item)
        return item

    def delete(self, item: WishlistItem) -> None:
        self.db.delete(item)
        self.db.commit()


class CouponRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def get_active(self, code: str) -> Coupon | None:
        return self.db.scalar(
            select(Coupon).where(Coupon.code == code, Coupon.is_active.is_(True))
        )


class OrderRepository:
    def __init__(self, db: Session) -> None:
        self.db = db

    def list_for_user(self, user_id: int) -> list[Order]:
        return list(
            self.db.scalars(
                select(Order)
                .options(joinedload(Order.items))
                .where(Order.user_id == user_id)
                .order_by(Order.created_at.desc())
            ).unique()
        )

    def list_all(self) -> list[Order]:
        return list(
            self.db.scalars(
                select(Order)
                .options(joinedload(Order.items), joinedload(Order.user))
                .order_by(Order.created_at.desc())
            ).unique()
        )

    def get(self, order_id: int) -> Order | None:
        return self.db.scalar(
            select(Order).options(joinedload(Order.items)).where(Order.id == order_id)
        )

    def create(self, order: Order) -> Order:
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order

    def save(self, order: Order) -> Order:
        self.db.add(order)
        self.db.commit()
        self.db.refresh(order)
        return order

    def count(self) -> int:
        return self.db.scalar(select(func.count(Order.id))) or 0

    def total_revenue(self) -> float:
        return float(self.db.scalar(select(func.coalesce(func.sum(Order.total), 0.0))) or 0.0)
