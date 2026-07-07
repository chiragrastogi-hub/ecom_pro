"""Seed the database with an admin user, customers, categories, products and coupons."""
from sqlalchemy import select
from sqlalchemy.orm import Session

from app.core.config import settings
from app.core.logging_config import get_logger
from app.core.security import hash_password
from app.database.session import SessionLocal
from app.models.models import (
    Category,
    Coupon,
    CouponType,
    Product,
    User,
    UserRole,
)
from app.services.catalog_service import slugify

logger = get_logger(__name__)

CATEGORIES = [
    ("Electronics", "Phones, laptops and gadgets"),
    ("Fashion", "Clothing, shoes and accessories"),
    ("Home & Kitchen", "Everything for your home"),
    ("Books", "Fiction and non-fiction"),
    ("Sports", "Gear and equipment"),
]

PRODUCTS = [
    ("Wireless Noise-Cancelling Headphones", "Immersive sound with 30h battery life.", 199.99, "https://picsum.photos/seed/headphones/600/400", 25, "SoundMax", "Electronics"),
    ("4K Smart TV 55\"", "Ultra HD display with streaming apps built in.", 499.00, "https://picsum.photos/seed/tv/600/400", 12, "VisionPlus", "Electronics"),
    ("Mechanical Keyboard", "RGB backlit, hot-swappable switches.", 89.99, "https://picsum.photos/seed/keyboard/600/400", 40, "KeyForge", "Electronics"),
    ("Running Shoes", "Lightweight cushioned shoes for daily runs.", 79.99, "https://picsum.photos/seed/shoes/600/400", 60, "StridePro", "Sports"),
    ("Yoga Mat", "Non-slip eco-friendly exercise mat.", 29.99, "https://picsum.photos/seed/yoga/600/400", 100, "ZenFit", "Sports"),
    ("Denim Jacket", "Classic fit denim jacket for all seasons.", 59.99, "https://picsum.photos/seed/jacket/600/400", 35, "UrbanThread", "Fashion"),
    ("Leather Wallet", "Genuine leather bifold wallet.", 39.99, "https://picsum.photos/seed/wallet/600/400", 80, "Craftsman", "Fashion"),
    ("Stainless Steel Cookware Set", "10-piece non-stick cookware set.", 149.99, "https://picsum.photos/seed/cookware/600/400", 18, "ChefLine", "Home & Kitchen"),
    ("Espresso Machine", "Barista-quality espresso at home.", 249.99, "https://picsum.photos/seed/espresso/600/400", 15, "BrewMaster", "Home & Kitchen"),
    ("The Pragmatic Programmer", "A classic guide to software craftsmanship.", 42.50, "https://picsum.photos/seed/book1/600/400", 50, "Addison-Wesley", "Books"),
    ("Clean Code", "A handbook of agile software craftsmanship.", 38.00, "https://picsum.photos/seed/book2/600/400", 45, "Prentice Hall", "Books"),
    ("Smart Fitness Watch", "Heart-rate, GPS and sleep tracking.", 129.99, "https://picsum.photos/seed/watch/600/400", 30, "PulseTech", "Electronics"),
]

COUPONS = [
    ("WELCOME10", CouponType.PERCENT.value, 10.0),
    ("SAVE20", CouponType.FIXED.value, 20.0),
]


def seed(db: Session) -> None:
    """Populate the database if it is empty. Idempotent."""
    if db.scalar(select(User).limit(1)):
        logger.info("Database already seeded; skipping.")
        return

    logger.info("Seeding database...")

    # Admin + customers
    db.add(
        User(
            username="admin",
            email=settings.ADMIN_EMAIL,
            full_name="Site Administrator",
            hashed_password=hash_password(settings.ADMIN_PASSWORD),
            role=UserRole.ADMIN.value,
        )
    )
    for i in range(1, 3):
        db.add(
            User(
                username=f"customer{i}",
                email=f"customer{i}@golden.com",
                full_name=f"Customer {i}",
                hashed_password=hash_password("Customer@123"),
                role=UserRole.CUSTOMER.value,
            )
        )

    # Categories
    category_map: dict[str, Category] = {}
    for name, description in CATEGORIES:
        cat = Category(name=name, slug=slugify(name), description=description)
        db.add(cat)
        category_map[name] = cat
    db.flush()

    # Products
    for title, desc, price, img, stock, brand, cat_name in PRODUCTS:
        db.add(
            Product(
                title=title,
                description=desc,
                price=price,
                image_url=img,
                stock=stock,
                brand=brand,
                category_id=category_map[cat_name].id,
            )
        )

    # Coupons
    for code, ctype, amount in COUPONS:
        db.add(Coupon(code=code, discount_type=ctype, amount=amount, is_active=True))

    db.commit()
    logger.info("Seeding complete: admin '%s' / password '%s'", settings.ADMIN_EMAIL, settings.ADMIN_PASSWORD)


def run_seed() -> None:
    db = SessionLocal()
    try:
        seed(db)
    finally:
        db.close()


if __name__ == "__main__":
    from app.database.session import Base, engine
    import app.models  # noqa: F401  ensure models are registered

    Base.metadata.create_all(bind=engine)
    run_seed()
