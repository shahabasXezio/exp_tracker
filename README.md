# Spendly

Spendly is a small expense tracker built with Django. It is server-rendered and designed for a straightforward add, edit, filter, and review workflow.

## Run locally

You need Python 3.10 or newer.

```bash
python -m venv .venv
```

Activate the virtual environment:

```powershell
# Windows PowerShell
.venv\Scripts\Activate.ps1
```

```bash
# macOS or Linux
source .venv/bin/activate
```

Install the Python dependencies, apply the checked-in migrations, and start Django:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py runserver
```

Open <http://127.0.0.1:8000/>. The dashboard is at `/`; `/history/` shows the latest action for each expense that still exists.

## What is included

- Add and edit expenses with a title, rupee amount, category, date, and optional note.
- Validate required fields, rupee amounts from ₹0.01 to ₹9,999,999,999.99 with up to two decimal places, and dates that are not in the future. New expenses default to today.
- Choose from Food, Transport, Shopping, Bills, Entertainment, and Other.
- Search titles, filter by category and date range, sort, and paginate. The default order is newest date first.
- Review the selected month’s total, count, top category, and category-by-category spending.
- See whether each remaining expense was added or last edited on the History page.
- Permanently delete an expense after confirmation.
- Use responsive Bootstrap grid and form styles with a small app-specific stylesheet.

## Why this stack

I chose Django because this is a backend-focused CRUD app and Django gets models, validation, forms, migrations, and server-rendered pages working quickly. I did not want a separate React frontend, API, and npm build setup for these screens.

The pages render on the server. HTMX enhances navigation, filtering, and pagination by requesting HTML from Django and swapping the relevant page area. Search waits briefly while you type; changing the month refreshes the monthly summary. This keeps the app responsive without moving expense state into a separate client-side application.

SQLite is the default because it is included with Python and needs no database server. PostgreSQL is supported through `DATABASE_URL` for a hosted deployment. SQLite is convenient for local work, but a deployment with temporary disk storage can lose its SQLite file when restarted; use PostgreSQL when the deployed data needs durable storage.

Bootstrap CSS and HTMX are loaded from CDNs. There is no frontend build step, but the browser needs network access to fetch those files. The app-specific CSS is served locally by Django/WhiteNoise.

## Database configuration

With `DATABASE_URL` unset, Django stores data in `db.sqlite3` in the project directory. To use PostgreSQL, install the dependencies in `requirements.txt` and set a PostgreSQL URL:

```text
DATABASE_URL=postgresql://expense_user:password@db-host:5432/expense_tracker
```

The checked-in migrations rename the old Food and Bills categories, move the removed Health and Travel categories to Other, and permanently remove any expenses that were previously marked deleted.

For example, in Windows PowerShell:

```powershell
$env:DATABASE_URL = "postgresql://expense_user:password@localhost:5432/expense_tracker"
python manage.py migrate
python manage.py runserver
```

For a local SQLite run, leave `DATABASE_URL` unset. `.env.example` lists the supported settings, but Django does not load that file automatically; set environment variables in your shell or deployment platform.

## Deliberately kept small

- No React SPA or JSON API: the app’s forms, table, and summary do not need a separate frontend state layer.
- No Redis cache: the current dataset is small, and Django performs filtering, pagination, and summary aggregation in the database. A cache would add another service and a stale-data problem without a clear benefit here.
- No full audit log, deleted-item archive, or restore flow: deletion removes the expense row from the database. History keeps only the latest added/edited action on each existing row; editing changes that row’s action to Edited, so earlier versions are not retained.
- No accounts or per-user data separation: this test app has one shared expense list.

If the app later needs multi-user access or a permanent edit trail, those should be added as explicit features with their own data model and access rules.




## Deployment

Set these environment variables on the host:

```text
DJANGO_SECRET_KEY=<a long random secret>
DJANGO_DEBUG=false
DJANGO_ALLOWED_HOSTS=your-domain.example
DJANGO_CSRF_TRUSTED_ORIGINS=https://your-domain.example
DATABASE_URL=postgresql://user:password@host:5432/database
```

Then install the requirements, run migrations, collect static files, and start Gunicorn:

```bash
pip install -r requirements.txt
python manage.py migrate
python manage.py collectstatic --noinput
gunicorn exp_tracker.wsgi:application
```

WhiteNoise serves the collected local static files. The PostgreSQL driver and Gunicorn are included in `requirements.txt`.
