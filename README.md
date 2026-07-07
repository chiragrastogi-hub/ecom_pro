# Golden_response — 3-Tier E-Commerce Platform

A production-grade, full-stack e-commerce application built as three cleanly
separated tiers:

- **Presentation** — React 18 + Vite SPA (`Frontend/`)
- **Business** — FastAPI with a routers → services → repositories layering (`Backend/`)
- **Data** — SQLite via SQLAlchemy 2.0 ORM

## Features

- JWT authentication (access + refresh) with bcrypt password hashing
- Role-based authorization (customer / admin)
- Product catalog: search, category filter, sort, pagination
- Categories, product reviews with auto-updating average ratings
- Cart with server-computed subtotal/tax/shipping totals
- Wishlist
- Mock checkout with coupon codes, stock validation, stock deduction and order creation
- Order history, order cancellation (restores stock)
- Admin dashboard: stats, low-stock alerts, product create/edit/delete
- Light/dark theme, toast notifications, responsive UI
- Centralized error handling, logging, and a pytest suite

## Repository layout

```
Golden_response/
├── Backend/    # FastAPI app, models, services, repositories, tests
├── Frontend/   # React + Vite SPA
├── .gitignore
├── README.md
├── package.json
└── package-lock.json
```

## Quick start

You need **two terminals** — one for the backend, one for the frontend.

### 1. Backend (http://localhost:8000)

```powershell
cd Backend
python -m venv .venv
.\.venv\Scripts\Activate.ps1        # macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
copy .env.example .env              # macOS/Linux: cp .env.example .env
uvicorn app.main:app --reload
```

On first run the database is created and seeded automatically. API docs live at
http://localhost:8000/docs.

### 2. Frontend (http://localhost:5173)

```powershell
cd Frontend
npm install
npm run dev
```

Open http://localhost:5173.

## Seed accounts

| Role     | Email                | Password     |
|----------|----------------------|--------------|
| Admin    | admin@golden.com     | Admin@123    |
| Customer | customer1@golden.com | Customer@123 |

Sample coupons: `WELCOME10` (10% off), `SAVE20` ($20 off).

## Tests

```powershell
cd Backend
pytest
```

## Architecture notes

- **Layer separation:** React never contains business logic; routers are thin and
  delegate to services; services hold all business rules and raise domain
  exceptions; repositories are the only place that touches the database.
- **Security:** passwords are bcrypt-hashed; JWTs are signed with a configurable
  secret; protected endpoints use FastAPI dependencies (`get_current_user`,
  `require_admin`); CORS is restricted to the configured frontend origin.
- **Checkout** is a mock flow (no real payment gateway): it validates stock,
  applies a coupon, deducts stock and clears the cart in a single transaction.

## Tech stack

| Layer      | Technologies                                             |
|------------|----------------------------------------------------------|
| Frontend   | React 18, React Router 6, Axios, Vite, Context API       |
| Backend    | FastAPI, SQLAlchemy 2.0, Pydantic v2, python-jose, passlib |
| Database   | SQLite                                                   |
| Testing    | pytest, httpx                                            |
