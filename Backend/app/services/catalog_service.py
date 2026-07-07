"""Product, category and review business logic."""
import re

from sqlalchemy.orm import Session

from app.models.models import Category, Product, Review
from app.repositories.repositories import (
    CategoryRepository,
    ProductRepository,
    ReviewRepository,
)
from app.schemas.schemas import (
    CategoryCreate,
    ProductCreate,
    ProductUpdate,
    ReviewCreate,
)
from app.services.exceptions import ConflictError, NotFoundError


def slugify(value: str) -> str:
    slug = re.sub(r"[^a-z0-9]+", "-", value.lower()).strip("-")
    return slug or "category"


class CatalogService:
    def __init__(self, db: Session) -> None:
        self.db = db
        self.products = ProductRepository(db)
        self.categories = CategoryRepository(db)
        self.reviews = ReviewRepository(db)

    # ---- Categories ----
    def list_categories(self) -> list[Category]:
        return self.categories.list()

    def create_category(self, data: CategoryCreate) -> Category:
        slug = slugify(data.name)
        if self.categories.get_by_slug(slug):
            raise ConflictError("Category already exists")
        return self.categories.create(
            Category(name=data.name, slug=slug, description=data.description)
        )

    def update_category(self, category_id: int, data: CategoryCreate) -> Category:
        category = self._get_category(category_id)
        category.name = data.name
        category.slug = slugify(data.name)
        category.description = data.description
        return self.categories.save(category)

    def delete_category(self, category_id: int) -> None:
        self.categories.delete(self._get_category(category_id))

    def _get_category(self, category_id: int) -> Category:
        category = self.categories.get(category_id)
        if not category:
            raise NotFoundError("Category not found")
        return category

    # ---- Products ----
    def search_products(self, **kwargs) -> tuple[list[Product], int]:
        return self.products.search(**kwargs)

    def get_product(self, product_id: int) -> Product:
        product = self.products.get(product_id)
        if not product:
            raise NotFoundError("Product not found")
        return product

    def create_product(self, data: ProductCreate) -> Product:
        if data.category_id is not None:
            self._get_category(data.category_id)
        return self.products.create(Product(**data.model_dump()))

    def update_product(self, product_id: int, data: ProductUpdate) -> Product:
        product = self.get_product(product_id)
        updates = data.model_dump(exclude_unset=True)
        if updates.get("category_id") is not None:
            self._get_category(updates["category_id"])
        for key, value in updates.items():
            setattr(product, key, value)
        return self.products.save(product)

    def delete_product(self, product_id: int) -> None:
        self.products.delete(self.get_product(product_id))

    # ---- Reviews ----
    def list_reviews(self, product_id: int) -> list[Review]:
        self.get_product(product_id)
        return self.reviews.list_for_product(product_id)

    def add_review(self, user_id: int, product_id: int, data: ReviewCreate) -> Review:
        self.get_product(product_id)
        if self.reviews.get_user_review(user_id, product_id):
            raise ConflictError("You have already reviewed this product")
        review = self.reviews.create(
            Review(
                user_id=user_id,
                product_id=product_id,
                rating=data.rating,
                comment=data.comment,
            )
        )
        self._recalculate_rating(product_id)
        return review

    def _recalculate_rating(self, product_id: int) -> None:
        avg, count = self.reviews.aggregate(product_id)
        product = self.products.get(product_id)
        if product:
            product.rating = round(avg, 2)
            product.review_count = count
            self.products.save(product)
