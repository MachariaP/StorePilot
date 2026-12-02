# Changes from the course

Each entry: what the video does, what this repo does, and why.

## Lecture 7: Django Project Setup

| Video | StorePilot | Why |
|---|---|---|
| Django 4.2, DRF 3.14 | Django 5.2 LTS, current DRF (see `backend/requirements.txt`) | Django 4.2 no longer gets security updates |
| `SECRET_KEY` written in `settings.py` | Read from `DJANGO_SECRET_KEY`, random if unset | Keeps the key out of Git. Set it before deploying |
| Project created one folder too deep, then moved | `startproject backend .` | Same final layout |

## Lecture 8: Custom Django Admin (Jazzmin)

| Video | StorePilot | Why |
|---|---|---|
| Jazzmin 2.6.0 | Jazzmin 3.0.5 | Current release, installed for Django 5.2 |
| `dark_mode_theme` UI tweak | `default_theme_mode: 'dark'` | The old key is deprecated in Jazzmin 3 |
| Instructor's brand name and copyright | "StorePilot" | Own branding |
| Theme picked with the UI builder, builder left on | Values written in `settings.py`, builder off | Colours were read from video frames, so shades may differ slightly |
| Superuser with a sample password | Create your own: `python manage.py createsuperuser` | No shared password in the project |
| No test | `backend/api/tests.py` checks the themed admin loads | Catches breakage |
