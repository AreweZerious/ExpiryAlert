# ExpiryAlert — Frutiger Aero Edition

A multi-user medicine and grocery expiry tracker built with Flask. Each account has a private inventory. The interface uses a glossy, aquatic blue-and-green Frutiger Aero-inspired visual style.

## Features
- Registration, login, logout, secure password hashing, and CSRF protection.
- User-owned product records with server-side ownership checks.
- Add, edit, search, filter, sort, consume, discard, restore, and delete products.
- Automatic expiry labels: expired, expiring today, expiring soon (1–7 days), upcoming (8–30 days), and safe (>30 days).
- Personal dashboard, Chart.js analytics, history, settings, and CSV export.
- SQLite for local development; PostgreSQL-ready production configuration.

## Run locally
1. Install Python 3.10 or newer.
2. Create and activate a virtual environment.
3. Install dependencies: `pip install -r requirements.txt`
4. Copy `.env.example` to `.env` and set a long random `SECRET_KEY`.
5. Run: `python run.py`
6. Open `http://127.0.0.1:5000`.

The local SQLite database is created at `instance/expiryalert.db`.

## Android note
This project can be edited on Android, but installing native dependencies and running a public production server from a phone can be difficult. For public access, deploy it to a cloud host.

## Deploy (generic platform instructions)
1. Push this project to a private or public Git repository. Do not commit `.env` or database files.
2. Create a managed PostgreSQL database on your hosting provider.
3. Create a Python web service from the repository.
4. Build/install command: `pip install -r requirements.txt`
5. Start command: `gunicorn wsgi:app`
6. Set environment variables: `SECRET_KEY` to a long random secret, `DATABASE_URL` to the provider's PostgreSQL URL, and `FLASK_ENV=production`.
7. Enable HTTPS on the hosting provider and test registration, login, inventory operations, and two-account isolation.

Some providers supply a free trial or limited free tier; availability, sleep behavior, and database charges change. Check current provider pricing before publishing.

## Existing single-user database
The original uploaded `app.py` uses a separate SQLite `Products` table with no user ownership. This new application deliberately does not import those records automatically: assigning old records to an account without confirmation could expose them to the wrong person. If you have an `expiryalert.db`, keep an untouched backup. A safe migration should be performed only after choosing which account owns those old records.

## Security notes
- Product lookups always include the authenticated user's ID.
- Forms use CSRF protection.
- Passwords are stored as Werkzeug hashes.
- Set a strong `SECRET_KEY` and use HTTPS in production.
- Add rate limiting, email verification, password reset, backups, and monitoring before treating this as a high-availability public service.

## Tests
Install development dependencies with `pip install -r requirements-dev.txt`, then run `pytest`. The included tests cover registration and cross-account inventory isolation.

## Public deployment (Render + Neon)

This project is configured for a Render Python web service and an external PostgreSQL database. For a small demo, Render's free web service can be used, but it sleeps after inactivity. Render's free Postgres expires after 30 days, so do not use it for long-term user data. A Neon Free Postgres database is an alternative for a prototype; it has usage and storage limits and can scale to zero. Review current provider terms and limits before relying on it.

1. Put the contents of this project folder in a Git repository. Do not upload `.env`, database files, or secrets.
2. Create a PostgreSQL project with a provider such as Neon. Copy its connection string privately; never paste it into source code or a public repository.
3. In Render, create a new Web Service and connect the repository. Render can read `render.yaml`; alternatively use build command `pip install -r requirements.txt` and start command `gunicorn wsgi:app`.
4. Set `DATABASE_URL` to the PostgreSQL connection string and `SECRET_KEY` to a long random secret. Set `FLASK_ENV=production`.
5. Deploy, wait for the build to finish, and test `/healthz`, registration, login, product creation, and two-account isolation.
6. Keep database backups and monitor provider usage. A free web service may sleep; a free database has limits and is not a high-availability production setup.
