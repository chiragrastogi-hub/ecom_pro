"""Product catalog and review routes."""
from fastapi import APIRouter, Depends, Query, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import get_current_user, require_admin
from app.models.models import User
from app.schemas.schemas import (
    Message,
    ProductCreate,
    ProductList,
    ProductOut,
    ProductUpdate,
    ReviewCreate,
    ReviewOut,
)
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/products", tags=["products"])


@router.get("", response_model=ProductList)
def list_products(
    search: str | None = None,
    category: int | None = None,
    min_price: float | None = Query(default=None, ge=0),
    max_price: float | None = Query(default=None, ge=0),
    in_stock: bool | None = None,
    sort: str | None = Query(default="newest"),
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=12, ge=1, le=100),
    db: Session = Depends(get_db),
) -> ProductList:
    items, total = CatalogService(db).search_products(
        search=search,
        category_id=category,
        min_price=min_price,
        max_price=max_price,
        in_stock=in_stock,
        sort=sort,
        page=page,
        page_size=page_size,
    )
    pages = (total + page_size - 1) // page_size
    return ProductList(
        items=[ProductOut.model_validate(p) for p in items],
        total=total,
        page=page,
        page_size=page_size,
        pages=pages,
    )


@router.get("/{product_id}", response_model=ProductOut)
def get_product(product_id: int, db: Session = Depends(get_db)) -> ProductOut:
    return CatalogService(db).get_product(product_id)


@router.post("", response_model=ProductOut, status_code=status.HTTP_201_CREATED)
def create_product(
    data: ProductCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ProductOut:
    return CatalogService(db).create_product(data)


@router.put("/{product_id}", response_model=ProductOut)
def update_product(
    product_id: int,
    data: ProductUpdate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> ProductOut:
    return CatalogService(db).update_product(product_id, data)


@router.delete("/{product_id}", response_model=Message)
def delete_product(
    product_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Message:
    CatalogService(db).delete_product(product_id)
    return Message(detail="Product deleted")


@router.get("/{product_id}/reviews", response_model=list[ReviewOut])
def list_reviews(product_id: int, db: Session = Depends(get_db)) -> list[ReviewOut]:
    return CatalogService(db).list_reviews(product_id)


@router.post(
    "/{product_id}/reviews", response_model=ReviewOut, status_code=status.HTTP_201_CREATED
)
def add_review(
    product_id: int,
    data: ReviewCreate,
    current_user: User = Depends(get_current_user),
    db: Session = Depends(get_db),
) -> ReviewOut:
    return CatalogService(db).add_review(current_user.id, product_id, data)
