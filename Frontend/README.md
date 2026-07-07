# Golden_response — Frontend (React + Vite)

Single-page e-commerce storefront built with React 18, React Router 6 and Axios.
Global state uses the Context API (Auth, Cart, Theme, Toast).

## Requirements

- Node.js 18+

## Setup

```powershell
cd Frontend
npm install
copy .env.example .env     # optional; defaults to http://localhost:8000
```

Set `VITE_API_URL` in `.env` if your backend runs on a different URL.

## Run

```powershell
npm run dev
```

App runs at http://localhost:5173 (make sure the backend is running first).

## Build

```powershell
npm run build      # outputs to dist/
npm run preview    # preview the production build
```

## Structure

```
src/
├── api/         # axios instance + JWT interceptor + refresh handling
├── components/  # Navbar, Footer, ProductCard, Pagination, Loader, EmptyState, ProtectedRoute
├── context/     # AuthContext, CartContext, ThemeContext, ToastContext
├── pages/       # Home, ProductList, ProductDetail, Cart, Checkout, Orders,
│                #   Wishlist, Profile, Login, Register, AdminDashboard, NotFound
├── services/    # typed API wrappers per domain
├── styles/      # global CSS (light/dark themes, responsive)
├── App.jsx      # routes (lazy-loaded) + protected/admin guards
└── main.jsx     # providers + router bootstrap
```

## Features

- JWT auth with automatic token attach + silent refresh on 401.
- Protected routes (cart, checkout, orders, wishlist, profile) and an admin-only
  route (dashboard).
- Product browsing with search, category filter, sort and pagination.
- Cart with live server-computed totals; wishlist; mock checkout with coupons.
- Reviews with star ratings; profile + password management.
- Admin dashboard: stats, low-stock alerts, product create/edit/delete.
- Light/dark theme toggle, toast notifications, loading and empty states,
  responsive layout, and code-splitting via lazy routes.
