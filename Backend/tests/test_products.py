"""Product listing and filtering tests."""


def test_list_products_empty(client):
    resp = client.get("/products")
    assert resp.status_code == 200
    body = resp.json()
    assert body["total"] == 0
    assert body["items"] == []


def test_get_seeded_product(client, seeded_product):
    resp = client.get(f"/products/{seeded_product}")
    assert resp.status_code == 200
    assert resp.json()["title"] == "Test Widget"


def test_product_not_found(client):
    assert client.get("/products/9999").status_code == 404


def test_search_and_filter(client, seeded_product):
    assert client.get("/products", params={"search": "Widget"}).json()["total"] == 1
    assert client.get("/products", params={"search": "nomatch"}).json()["total"] == 0
    assert client.get("/products", params={"min_price": 100}).json()["total"] == 0
    assert client.get("/products", params={"max_price": 100}).json()["total"] == 1


def test_create_product_requires_admin(client, seeded_product):
    from tests.conftest import register_and_login

    headers = register_and_login(client)
    resp = client.post(
        "/products",
        json={"title": "X", "price": 5, "stock": 1},
        headers=headers,
    )
    assert resp.status_code == 403
