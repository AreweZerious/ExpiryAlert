# ExpiryAlert Project State

## Status
Initial complete implementation generated. Not yet deployed to a public host.

## Implemented
- Flask application factory and configuration.
- Registration/login/logout with password hashing and CSRF protection.
- User and Product SQLAlchemy models.
- Per-user inventory ownership checks on edit, status changes, and deletion.
- Dashboard, expiry alerts, product CRUD, search/filter/sort, history, analytics, settings, CSV export.
- Frutiger Aero-inspired responsive UI.
- SQLite local setup and PostgreSQL-ready configuration.
- Basic account-isolation tests.

## Next steps
1. Install dependencies and run locally.
2. Test all forms and routes on desktop and mobile.
3. Run automated tests.
4. Add rate limiting, email verification, password reset, and database migrations if required.
5. Choose a hosting provider, provision PostgreSQL, set environment variables, and deploy.
6. If the old `expiryalert.db` exists, back it up and decide which account should own its existing products before migrating.

## Important architecture
- `app/__init__.py`: application factory.
- `app/models.py`: User and Product.
- `app/auth.py`: authentication routes.
- `app/products.py`: inventory and history routes.
- `app/main.py`: landing, dashboard, analytics, settings, export.
- `app/templates/`: Jinja pages.
- `app/static/`: CSS and JavaScript.

## Database
`User` owns many `Product` rows. Every product query/action is scoped to `current_user.id`.
