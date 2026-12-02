# StorePilot

A multi-vendor online store with a Django REST backend and a React frontend. Work in progress.

## What works today

- Sign-in by email, with a profile created for every user
- API registration, login and token refresh (JWT)
- Interactive API documentation (Swagger)
- Themed admin for managing users and profiles
- React frontend scaffold (no store pages yet)

## Requirements

Python 3.12, Node.js (a current LTS release) and Git.

## Backend

```bash
cd backend
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp .env.example .env              # then set DJANGO_SECRET_KEY
venv/bin/python manage.py migrate
venv/bin/python manage.py createsuperuser
venv/bin/python manage.py runserver
```

Admin: <http://127.0.0.1:8000/admin/> (sign in with your email).
Interactive API docs: <http://127.0.0.1:8000/>.

| API endpoint (POST) | Purpose |
|---|---|
| `/api/v1/user/register/` | Create an account |
| `/api/v1/user/token/` | Log in |
| `/api/v1/user/token/refresh/` | Renew tokens |

Tests: `venv/bin/python manage.py test`

## Frontend

```bash
cd frontend
npx yarn@1 install
npx yarn@1 dev
```

## Before production

`DEBUG` is still on, the login endpoint has no rate limit, and there is no server-side logout, and the API docs are public.

## Differences from the course

Logged in [docs/CHANGES.md](docs/CHANGES.md).
