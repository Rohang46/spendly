# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## Project overview

Spendly is a Flask-based personal expense tracker being built as a step-by-step learning exercise. `app.py` currently contains scaffolding with placeholder routes marking unfinished steps (e.g. "Logout — coming in Step 3", "Add expense — coming in Step 7"). When asked to implement a route or feature, check the placeholder's stated step number and the shape of the finished routes (`/`, `/register`, `/login`) for the expected pattern before writing new code. `database/db.py` (Step 1) is implemented; `app.py` is not yet wired to it.

## Commands

```bash
# Setup (Windows, from expense-tracker/)
python -m venv ../venv
../venv/Scripts/activate
pip install -r requirements.txt

# Initialize + seed the SQLite dev database (one-time, safe to re-run)
python database/db.py

# Run the app (starts on port 5001)
python app.py

# Run tests
pytest
pytest path/to/test_file.py::test_name   # single test
```

There is no `venv/` inside `expense-tracker/` itself — the shared virtualenv lives one level up at the `Agentic Coding` folder root.

## Architecture

- **`app.py`** — single Flask application entrypoint. All routes are currently defined directly on `app` (no blueprints). Finished routes render Jinja templates via `render_template`; unfinished routes return placeholder strings and are expected to be replaced with real logic + templates as each step is implemented.
- **`database/db.py`** — SQLite access layer: `get_db(db_path=DB_PATH)` (plain connection factory, `row_factory=sqlite3.Row`, foreign keys enabled — not `flask.g`-scoped, since `app.py` has no app-context wiring yet; whichever step first wires `app.py` to the DB should add `g`/`teardown_appcontext` at that point), `init_db()` (idempotent `CREATE TABLE IF NOT EXISTS` for `users`/`categories`/`expenses`), and `seed_db()` (idempotent — seeds 7 fixed categories, a demo user with a hashed password, and demo expenses). DB file lives at `expense-tracker/expense_tracker.db` (gitignored). Re-exported via `database/__init__.py` — prefer `from database import get_db` over `from database.db import get_db`. Run `python database/db.py` directly (not `python -m database.db` — the `__init__.py` re-export causes a double-import `RuntimeWarning` under `-m`).
- **`templates/`** — Jinja templates using template inheritance: `base.html` defines the shared shell (nav, footer, font/CSS links) with `{% block title/head/content/scripts %}`; page templates (`landing.html`, `login.html`, `register.html`) extend it. Auth forms (`login.html`, `register.html`) already post to `/login` and `/register` and expect an `error` template variable to render validation/auth failures.
- **`static/`** — plain CSS (`css/style.css`) and vanilla JS (`js/main.js`), no build step or bundler.
- The app is not yet wired to the database — routes render static/placeholder content only. Session/auth handling, expense CRUD, and DB wiring are all part of the remaining steps.

## Conventions

- Currency is displayed in ₹ (INR); keep this when adding expense-related UI.
- Route handlers stay thin and template-driven — match the existing style (no request parsing/validation logic yet exists to model against, so follow standard Flask patterns: validate in the route, pass `error` into the template on failure).
