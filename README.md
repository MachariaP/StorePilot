# StorePilot

A multi-vendor online store with a Django REST backend and a React frontend. Work in progress.

## What works today

- Sign-in by email, with a profile created for every user
- Home page listing products and categories, and a page for each product
- A cart: add from either page, change quantities, remove items, see totals, create an order, review it at checkout, apply a coupon and pay by M-Pesa or by card through Stripe (each needs its own test keys, see `backend/.env.example`)
- Vendor area for shop owners: figures and charts, their products and sales, earnings, coupons, review replies, notifications, shop settings, and a public shop page including adding, editing and deleting products
- Customer account: paid orders and invoices, wishlist, notifications and profile settings
- Product search from the header
- Product reviews: signed-in shoppers write them, and they appear once approved in the admin
- After payment: notifications for the buyer and vendors (visible in the admin) and order emails (printed in the server terminal until SMTP is set up)
- Prices in Kenyan shillings, with a US dollar estimate (enter product prices in KES)
- Public API for categories and products
- Store data managed in the admin: vendors, categories, products, carts, orders, reviews, FAQs, wishlists, notifications and coupons
- API registration, login and token refresh (JWT)
- Interactive API documentation (Swagger)
- Themed admin for managing users and profiles
- Website pages to register, log in, log out and reset a forgotten password, styled with Bootstrap, with automatic token renewal

## Requirements

Python 3.12, Node.js (a current LTS release) and Git.

## Backend

```bash
cd backend
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp .env.example .env              # then set DJANGO_SECRET_KEY (and STRIPE_SECRET_KEY to take test payments)
venv/bin/python manage.py migrate
venv/bin/python manage.py createsuperuser
venv/bin/python manage.py seed_demo   # optional: demo shops, products and sales around that superuser
venv/bin/python manage.py seed_catalogue   # optional: 130 more test products (--remove deletes them)
venv/bin/python manage.py runserver
```

Admin: <http://127.0.0.1:8000/admin/> (sign in with your email).
Interactive API docs: <http://127.0.0.1:8000/>.

| API endpoint (POST) | Purpose |
|---|---|
| `/api/v1/user/register/` | Create an account |
| `/api/v1/user/token/` | Log in |
| `/api/v1/user/token/refresh/` | Renew tokens |
| `/api/v1/user/password-reset/` | Request a reset link (5 per hour) |
| `/api/v1/user/password-change/` | Set a new password using the link |

| API endpoint (GET) | Returns |
|---|---|
| `/api/v1/category/` | Active categories |
| `/api/v1/products/` | Published products |
| `/api/v1/products/<slug>/` | One published product |
| `/api/v1/search/?query=…` | Published products whose title matches |
| `/api/v1/cart/?cart_id=…` | One cart (`POST` to `/api/v1/cart/` adds or updates a line) |
| `/api/v1/cart/totals/?cart_id=…` | That cart's totals |
| `/api/v1/cart/<line id>/?cart_id=…` | `DELETE` removes that line |
| `/api/v1/orders/` | `POST` turns a cart into an unpaid order |
| `/api/v1/checkout/<order id>/` | One order, for checkout |

Carts add the product's shipping, the country's tax (set under **Taxes** in the admin) and a service fee (`SERVICE_FEE_PERCENT`, default 10%).

No email service is set up yet: **reset links are printed in the backend terminal.**

Tests: `venv/bin/python manage.py test`

## Frontend

```bash
cd frontend
npx yarn@1 install
npx yarn@1 dev                    # opens on http://localhost:5173
npx yarn@1 test                   # frontend tests
```

Run the backend in one terminal and the frontend in another, then open <http://localhost:5173>. To use other addresses, see the `.env.example` files in `backend/` and `frontend/`.

## Before launch

Hosting steps are in [docs/deployment.md](docs/deployment.md), and tax, live payments, refunds and payouts in [docs/todo/going-live-payments.md](docs/todo/going-live-payments.md).

StorePilot is not ready for production. See the checklist in [docs/todo/before-launch.md](docs/todo/before-launch.md), and the settings and manual tests still open in [docs/todo/setup-and-testing.md](docs/todo/setup-and-testing.md).

## Differences from the course

Logged in [docs/CHANGES.md](docs/CHANGES.md).
