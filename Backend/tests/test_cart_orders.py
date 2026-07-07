"""Cart and checkout/order tests."""
from tests.conftest import register_and_login


def test_add_to_cart_and_totals(client, seeded_product):
    headers = register_and_login(client)
    resp = client.post(
        "/cart", json={"product_id": seeded_product, "quantity": 2}, headers=headers
    )
    assert resp.status_code == 200
    body = resp.json()
    assert body["subtotal"] == 50.0
    assert body["tax"] == 5.0  # 10% of 50
    assert len(body["items"]) == 1


def test_cart_respects_stock(client, seeded_product):
    headers = register_and_login(client)
    resp = client.post(
        "/cart", json={"product_id": seeded_product, "quantity": 999}, headers=headers
    )
    assert resp.status_code == 400


def test_checkout_deducts_stock_and_clears_cart(client, seeded_product):
    headers = register_and_login(client)
    client.post("/cart", json={"product_id": seeded_product, "quantity": 3}, headers=headers)

    resp = client.post("/orders", json={}, headers=headers)
    assert resp.status_code == 201
    order = resp.json()
    assert order["status"] == "Pending"
    assert order["items"][0]["quantity"] == 3

    # Cart cleared
    assert client.get("/cart", headers=headers).json()["items"] == []
    # Stock deducted 10 -> 7
    assert client.get(f"/products/{seeded_product}").json()["stock"] == 7


def test_checkout_empty_cart_rejected(client, seeded_product):
    headers = register_and_login(client)
    assert client.post("/orders", json={}, headers=headers).status_code == 400


def test_cancel_order_restores_stock(client, seeded_product):
    headers = register_and_login(client)
    client.post("/cart", json={"product_id": seeded_product, "quantity": 2}, headers=headers)
    order = client.post("/orders", json={}, headers=headers).json()

    resp = client.patch(f"/orders/{order['id']}/cancel", headers=headers)
    assert resp.status_code == 200
    assert resp.json()["status"] == "Cancelled"
    assert client.get(f"/products/{seeded_product}").json()["stock"] == 10
