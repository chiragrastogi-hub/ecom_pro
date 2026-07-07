"""Pytest fixtures: isolated in-memory database and API client."""
import pytest
from fastapi.testclient import TestClient
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker
from sqlalchemy.pool import StaticPool

import app.models  # noqa: F401  register models
from app.database.session import Base, get_db
from app.main import app
from app.models.models import Category, Product


@pytest.fixture()
def db_factory():
    """Provide an isolated in-memory database and a session factory."""
    engine = create_engine(
        "sqlite://",
        connect_args={"check_same_thread": False},
        poolclass=StaticPool,
    )
    Base.metadata.create_all(bind=engine)
    TestingSession = sessionmaker(bind=engine, autoflush=False, autocommit=False)
    yield TestingSession
    Base.metadata.drop_all(bind=engine)


@pytest.fixture()
def client(db_factory):
    """TestClient wired to the isolated DB. Lifespan is not triggered (no real seeding)."""

    def override_get_db():
        db = db_factory()
        try:
            yield db
        finally:
            db.close()

    app.dependency_overrides[get_db] = override_get_db
    test_client = TestClient(app)  # no context manager -> lifespan not run
    yield test_client
    app.dependency_overrides.clear()


@pytest.fixture()
def seeded_product(db_factory) -> int:
    """Insert one category and product; return the product id."""
    db = db_factory()
    try:
        category = Category(name="Electronics", slug="electronics", description="Gadgets")
        db.add(category)
        db.flush()
        product = Product(
            title="Test Widget",
            description="A widget for testing",
            price=25.0,
            image_url="http://example.com/w.png",
            stock=10,
            category_id=category.id,
        )
        db.add(product)
        db.commit()
        return product.id
    finally:
        db.close()


def register_and_login(client, username="alice", email="alice@test.com") -> dict[str, str]:
    """Register a customer and return an auth header."""
    client.post(
        "/auth/register",
        json={"username": username, "email": email, "password": "Password1"},
    )
    resp = client.post("/auth/token", data={"username": email, "password": "Password1"})
    token = resp.json()["access_token"]
    return {"Authorization": f"Bearer {token}"}
