# StorePilot

Multi-vendor store: Django REST backend, React frontend.

```bash
cd backend
python3 -m venv venv
venv/bin/pip install -r requirements.txt
cp .env.example .env   # then set DJANGO_SECRET_KEY
venv/bin/python manage.py runserver
```

Differences from the course are logged in [docs/CHANGES.md](docs/CHANGES.md).

```bash
cd frontend
npx yarn@1 install
npx yarn@1 dev
```
