# Golden_response — Backend (FastAPI)

A production-grade 3-tier e-commerce API built with FastAPI, SQLAlchemy 2.0 and
SQLite. Business logic lives in the service layer; all database access is isolated
in repositories; routers stay thin.

## Architecture

```
routers/       -> HTTP layer (thin controllers)
dependencies/  -> auth guards (get_current_user, require_admin)
services/      -> business logic (SOLID); raises domain exceptions
repositories/  -> all database access
models/        -> SQLAlchemy ORM models
schemas/       -> Pydantic v2 request/response models
core/          -> config, security (JWT + bcrypt), logging
database/      -> engine/session + seed
```

## Requirements

- Python 3.11+

## Setup

```powershell
cd Backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # Windows PowerShell
# source .venv/bin/activate         # macOS/Linux

pip install -r requirements.txt
copy .env.example .env              # cp .env.example .env on macOS/Linux
```

Edit `.env` and set a strong `SECRET_KEY` before deploying.

## Run

```powershell
uvicorn app.main:app --reload
```

- API: http://localhost:8000
- Interactive docs (Swagger): http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

On first startup the app creates the SQLite schema and seeds:

- 1 admin, 2 customers
- 5 categories, 12 products
- 2 coupons (`WELCOME10` = 10% off, `SAVE20` = $20 off)

### Seed credentials

| Role     | Email                | Password      |
|----------|----------------------|---------------|
| Admin    | admin@golden.com     | Admin@123     |
| Customer | customer1@golden.com | Customer@123  |
| Customer | customer2@golden.com | Customer@123  |

## Tests

```powershell
pytest
```

Tests run against an isolated in-memory SQLite database (no effect on your dev DB).

## Key Endpoints

| Method | Path                          | Auth      | Description                         |
|--------|-------------------------------|-----------|-------------------------------------|
| POST   | /auth/register                | public    | Register, returns tokens            |
| POST   | /auth/token                   | public    | Login (OAuth2 password), returns tokens |
| POST   | /auth/refresh                 | public    | Exchange refresh token for access   |
| GET    | /auth/me                      | user      | Current profile                     |
| PUT    | /auth/me                      | user      | Update profile                      |
| POST   | /auth/change-password         | user      | Change password                     |
| GET    | /products                     | public    | List with search/filter/sort/paginate |
| GET    | /products/{id}                | public    | Product detail                      |
| POST/PUT/DELETE | /products[/{id}]     | admin     | Manage products                     |
| GET    | /products/{id}/reviews        | public    | List reviews                        |
| POST   | /products/{id}/reviews        | user      | Add review (updates avg rating)     |
| GET    | /categories                   | public    | List categories                     |
| POST/PUT/DELETE | /categories[/{id}]   | admin     | Manage categories                   |
| GET/POST/PUT/DELETE | /cart[/{id}]     | user      | Cart operations (server totals)     |
| GET/POST/DELETE | /wishlist[/{pid}]    | user      | Wishlist operations                 |
| POST   | /orders                       | user      | Checkout (stock check + coupon)     |
| GET    | /orders                       | user      | Order history                       |
| GET    | /orders/{id}                  | user/admin| Order detail                        |
| PATCH  | /orders/{id}/cancel           | user      | Cancel a pending order              |
| GET    | /admin/stats                  | admin     | Sales/inventory statistics          |
| PATCH  | /admin/orders/{id}/status     | admin     | Update order status                 |

## Product query parameters

`/products?search=&category=&min_price=&max_price=&in_stock=&sort=&page=&page_size=`

`sort` accepts: `newest` (default), `price_asc`, `price_desc`, `rating`.

## Notes

- Passwords are hashed with bcrypt; JWT access + refresh tokens via python-jose.
- Checkout is a mock flow: it validates stock, applies an optional coupon,
  deducts stock and clears the cart (no real payment gateway).
