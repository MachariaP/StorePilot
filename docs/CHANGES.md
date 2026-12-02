# Changes from the course

Each entry: what the video does, what this repo does, and why.

## Lecture 7: Django Project Setup

| Video | StorePilot | Why |
|---|---|---|
| Django 4.2, DRF 3.14 | Django 5.2 LTS, current DRF (see `backend/requirements.txt`) | Django 4.2 no longer gets security updates |
| `SECRET_KEY` written in `settings.py` | Read from `DJANGO_SECRET_KEY`, random if unset | Keeps the key out of Git. Set it before deploying |
| Project created one folder too deep, then moved | `startproject backend .` | Same final layout |
