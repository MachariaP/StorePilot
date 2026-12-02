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

## Lecture 9: Static and Media Files

| Video | StorePilot | Why |
|---|---|---|
| `media/` folder created in the project | Same, but ignored by Git | User uploads do not belong in the repository |
| Collected-static folder name | `backend/staticfiles/` (ignored by Git) | The transcript is unclear on the exact name |
| `urls.py` serves media and static | Same | Works only with `DEBUG` on; handle before deployment |

## Local setup: `.env` file (not in the course so far)

`backend/.env` holds `DJANGO_SECRET_KEY`, loaded with python-dotenv and ignored by Git. `backend/.env.example` lists the variables.

## Lecture 10: What is React?

Theory only; no code changes.

## Lecture 11: React Project Setup

| Video | StorePilot | Why |
|---|---|---|
| Vite React template of the recording date | Current Vite template with React 19 | Current release; some later code may need small changes |
| `npm install --global yarn` | Yarn 1 run with `npx yarn@1` | No global install needed |
| React Router DOM pinned to an early 6.x release | Latest 6.x | Same API line, with fixes |
| Date library, `jwt-decode`, `js-cookie`, `axios`, `zustand` | `dayjs` and current releases of the rest | `jwt-decode` 4 uses `import { jwtDecode }` |
