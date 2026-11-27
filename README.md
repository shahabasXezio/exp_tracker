# Spendly expense tracker

A small Django expense tracker with server-rendered pages. Add, edit, and delete expenses; search, filter, sort, and paginate the list; and review totals for a selected month.

The History page keeps only the latest action on each expense. Removing an expense marks its existing row as deleted; “Clear deleted” permanently removes only those rows. Previous edit versions are not stored, and no cache or separate audit table is used.

The interface uses HTMX for enhanced navigation and Bootstrap's responsive grid and form styles from a CDN. The app has no frontend build step; the CDN stylesheet is fetched by the browser, and app-specific layout details remain in the local stylesheet.

## Run locally

```bash
python -m venv .venv
# Windows: .venv\Scripts\activate
# macOS/Linux: source .venv/bin/activate
pip install -r requirements.txt
python manage.py makemigrations
python manage.py migrate
python manage.py runserver
```

SQLite is used by default, so a database server is not needed for local development or a quick test deployment.

## Use PostgreSQL

Install dependencies from `requirements.txt`, then set `DATABASE_URL` to a PostgreSQL connection string. For example:

```text
DATABASE_URL=postgresql://expense_user:password@db-host:5432/expense_tracker
```

On Windows PowerShell, set it for the current terminal with:

```powershell
$env:DATABASE_URL = "postgresql://expense_user:password@localhost:5432/expense_tracker"
python manage.py migrate
python manage.py runserver
```

If `DATABASE_URL` is unset, Django uses the local `db.sqlite3`. Set `DJANGO_SECRET_KEY` and comma-separated `DJANGO_ALLOWED_HOSTS` in a hosted environment. `.env.example` shows the available settings; Django does not load that example file automatically.

For a basic WSGI deployment, install dependencies, run `python manage.py migrate` and `python manage.py collectstatic --noinput`, then start `gunicorn exp_tracker.wsgi:application`. WhiteNoise serves the app's static CSS through Gunicorn.
