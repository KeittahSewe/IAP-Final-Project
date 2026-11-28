# PesaTrack: Student Expense & Budget Tracker

IAP Final Project. The app is built up step by step as the course goes on.

## 1. What problem am I solving?

Many university students get money once a month (HELB, upkeep from family, or a part-time job) and run out before the month ends. Most spending happens in small amounts over M-Pesa or cash, so it is hard to see where the money went. PesaTrack lets a student set a monthly budget, record each expense in a few seconds, and see straight away how much is left and which category is eating the budget.

## 2. Who will use the application?

University and college students who manage their own monthly upkeep. Each student will have a private account and only see their own records.

## 3. What will users be able to do?

- Create an account and log in
- Set a budget for the month
- Add, view, edit and delete expenses (title, amount in KES, category, payment method, date, note)
- Search expenses and filter them by category or month
- See a dashboard with total spent, budget remaining, a warning when they go over budget and spending per category
- Get their data as JSON through an API

## Progress

- [x] Phase 1: HTML/CSS
- [x] Phase 2: Python
- [x] Phase 3: Django
- [x] Phase 4: Forms
- [x] Phase 5: Database
- [x] Phase 6: CRUD
- [x] Phase 7: Authentication
- [x] Phase 8: Security
- [x] Phase 9: APIs
- [x] Phase 10: Deployment

## Course concepts covered so far

| Concept | Where it is |
|---|---|
| HTML/CSS | `prototype/` (static mock-up pages), later `templates/` and `static/css/style.css` |
| Python | `python_basics/tracker.py` (classes, lists, dictionaries, file handling, a command-line version) |
| Django | `pesatrack/` project, `expenses/` app, templates that extend `base.html` |
| Forms | `expenses/forms.py` (validation, for example no expenses dated in the future) |
| Database | `expenses/models.py` (`Expense`, `MonthlyBudget`), migrations, Django admin |
| CRUD | Create, list, edit and delete views in `expenses/views.py`, with search, filters and pagination |
| Authentication | Sign up, log in, log out, `login_required`, every expense belongs to a user |
| Security | Secrets in environment variables, secure cookies and headers in production, users can't reach each other's data |
| APIs | `/api/expenses/` and `/api/summary/` return JSON |
| Deployment | WhiteNoise for static files, Gunicorn, `DEPLOYMENT.md` |

## Running it

```bash
python -m venv venv
# Windows
venv\Scripts\activate
# Mac/Linux
source venv/bin/activate

pip install -r requirements.txt
python manage.py migrate
python manage.py createsuperuser   # optional, for /admin
python manage.py runserver
```

Then open http://127.0.0.1:8000.

Run the tests with `python manage.py test`.

## Security notes

- Every form has a CSRF token
- Each user only sees their own expenses. Trying to open someone else's expense returns 404
- Passwords go through Django's password validators and are stored hashed
- `DJANGO_SECRET_KEY`, `DJANGO_DEBUG` and `DJANGO_ALLOWED_HOSTS` are read from environment variables (see `.env.example`)
- When `DEBUG` is off, cookies are sent over HTTPS only and extra security headers are switched on
- Log out is a POST request, so a link on another site can't log you out

## API

You need to be logged in (the API uses your browser session). If you aren't, it returns `401`.

| Endpoint | What it returns |
|---|---|
| `GET /api/expenses/?year=2026&month=11` | All your expenses for that month |
| `GET /api/summary/?year=2026&month=11` | Total, budget, amount remaining and totals per category |

If you leave out `year` and `month` you get the current month.

## Deployment

See `DEPLOYMENT.md` for step-by-step instructions for PythonAnywhere.

## Project structure

```
prototype/        phase 1 static HTML mock-up
python_basics/    phase 2 command-line version
pesatrack/        Django project settings and main URLs
expenses/         the Django app
templates/        shared templates (base layout and more)
static/css/       styling
```

## Ideas for later

- Export expenses to CSV
- Charts that compare spending across months
- Real-time budget alerts with WebSockets (Django Channels)
