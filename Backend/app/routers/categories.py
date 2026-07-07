"""Category routes (public list; admin-only mutations)."""
from fastapi import APIRouter, Depends, status
from sqlalchemy.orm import Session

from app.database.session import get_db
from app.dependencies.auth import require_admin
from app.models.models import User
from app.schemas.schemas import CategoryCreate, CategoryOut, Message
from app.services.catalog_service import CatalogService

router = APIRouter(prefix="/categories", tags=["categories"])


@router.get("", response_model=list[CategoryOut])
def list_categories(db: Session = Depends(get_db)) -> list[CategoryOut]:
    return CatalogService(db).list_categories()


@router.post("", response_model=CategoryOut, status_code=status.HTTP_201_CREATED)
def create_category(
    data: CategoryCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> CategoryOut:
    return CatalogService(db).create_category(data)


@router.put("/{category_id}", response_model=CategoryOut)
def update_category(
    category_id: int,
    data: CategoryCreate,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> CategoryOut:
    return CatalogService(db).update_category(category_id, data)


@router.delete("/{category_id}", response_model=Message)
def delete_category(
    category_id: int,
    _: User = Depends(require_admin),
    db: Session = Depends(get_db),
) -> Message:
    CatalogService(db).delete_category(category_id)
    return Message(detail="Category deleted")
