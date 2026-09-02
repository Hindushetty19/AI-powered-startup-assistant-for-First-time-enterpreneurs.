# UdyamAI — Django + MySQL Backend

Backend for the UdyamAI frontend (`index.html`): a REST API, built with
Django + Django REST Framework, backed by MySQL. It replaces the
`localStorage`-only logic in the original file (idea matching, viability
scoring, saved ventures) with real accounts and a real database.

## What's included

| App        | Purpose |
|------------|---------|
| `accounts` | User registration/login (token auth), profile (role, avatar), 1-click demo login |
| `ideas`    | The 18 business ideas from the original `IDEAS` array, now in MySQL, plus the matching/viability scoring engine ported from the frontend's JS |
| `ventures` | A logged-in user's saved business plans (matches `state.user.savedVentures`), with roadmap progress tracking |

Every idea in `ideas/fixtures/ideas_seed.json` was extracted directly from
your uploaded `index.html`'s `IDEAS` array — none of it was retyped by hand,
so the numbers (budgets, demand/competition scores, budget splits, risks,
SWOT) match exactly.

## 1. Set up MySQL

```sql
CREATE DATABASE udyamai_db CHARACTER SET utf8mb4 COLLATE utf8mb4_unicode_ci;
CREATE USER 'udyamai_user'@'localhost' IDENTIFIED BY 'change-this-password';
GRANT ALL PRIVILEGES ON udyamai_db.* TO 'udyamai_user'@'localhost';
FLUSH PRIVILEGES;
```

## 2. Install dependencies

```bash
python -m venv venv
source venv/bin/activate        # Windows: venv\Scripts\activate
pip install -r requirements.txt
```

`mysqlclient` needs MySQL's dev headers to build. If `pip install` fails on
it:
- **Ubuntu/Debian**: `sudo apt install default-libmysqlclient-dev build-essential pkg-config`
- **macOS**: `brew install mysql-client pkg-config` then
  `export PKG_CONFIG_PATH="/opt/homebrew/opt/mysql-client/lib/pkgconfig"`
- **Windows**: use the prebuilt wheel (`pip install mysqlclient` normally
  works with a recent Python + pip)

## 3. Configure environment

```bash
cp .env.example .env
```

Edit `.env` and set `DB_NAME` / `DB_USER` / `DB_PASSWORD` to match step 1,
and a real `SECRET_KEY` (any long random string). Set
`CORS_ALLOWED_ORIGINS` to wherever you're serving `index.html` from during
development (e.g. `http://127.0.0.1:5500` for VS Code's Live Server).

## 4. Migrate, seed, and create an admin user

```bash
python manage.py makemigrations accounts ideas ventures
python manage.py migrate
python manage.py seed_ideas
python manage.py createsuperuser
```

`seed_ideas` loads the 18 starter ideas. Re-run it any time — it's
idempotent (`update_or_create` on each idea's slug). Pass `--reset` to wipe
non-custom ideas first.

## 5. Run it

```bash
python manage.py runserver
```

API is now at `http://127.0.0.1:8000/api/`. Admin site at `/admin/`.

## API reference

### Auth (`/api/auth/`)
| Method | Path | Body | Notes |
|---|---|---|---|
| POST | `register/` | `{ name, email, password, role?, avatar? }` | Returns `{ token, user }` |
| POST | `login/` | `{ email, password }` | Returns `{ token, user }` |
| POST | `demo-login/` | — | Creates/reuses the fixed demo account (mirrors the frontend's "1-Click Demo Login") |
| POST | `logout/` | — | Requires `Authorization: Token <key>` header |
| GET  | `me/` | — | Current user |

### Ideas (`/api/ideas/`)
| Method | Path | Body | Notes |
|---|---|---|---|
| GET | `` | — | List all seed ideas. `?category=Food` and `?search=snacks` filters supported |
| GET | `<id>/` | — | Full idea detail (marketing, resources, risks, SWOT, etc.) |
| POST | `match/` | `{ skills, interests, budget, location, category?, limit? }` | Ranked list, same scoring weights as the original `scoreIdeas()` |
| POST | `<id>/viability/` | `{ budget, location }` | Same output shape as the original `computeViability()` |
| POST | `custom/` | full idea fields | Auth required. Saves an AI-synthesized idea outside the seed list |

### Ventures (`/api/ventures/`) — all require `Authorization: Token <key>`
| Method | Path | Body | Notes |
|---|---|---|---|
| GET | `` | — | List the logged-in user's saved ventures |
| POST | `` | `{ title, idea, inputs, calc, roadmap_done, viability }` | Save a plan |
| GET | `<id>/` | — | Load one |
| PUT/PATCH | `<id>/` | — | Update one |
| DELETE | `<id>/` | — | Delete one |
| PATCH | `<id>/roadmap/` | `{ step_key, done }` | Toggle a single roadmap checklist item |

All authenticated requests need the header:
```
Authorization: Token <token from register/login/demo-login>
```

## Connecting `index.html` to this API

The uploaded frontend currently does everything in JS with `localStorage`.
To wire it up, replace the local `IDEAS` array / `scoreIdeas()` /
`computeViability()` / `saveState()` calls with `fetch()` calls to the
endpoints above, e.g.:

```js
const res = await fetch('http://127.0.0.1:8000/api/ideas/match/', {
  method: 'POST',
  headers: { 'Content-Type': 'application/json' },
  body: JSON.stringify({ skills, interests, budget, location })
});
const { results } = await res.json();
```

That rewire wasn't in scope here (this was just the backend), so the
current `index.html` still runs standalone — the API is ready whenever
you want to connect it.

## Project layout

```
udyamai_backend/
├── manage.py
├── requirements.txt
├── .env.example
├── udyamai/          # project settings, root urls
├── accounts/         # users, profiles, auth endpoints
├── ideas/            # BusinessIdea model, scoring engine, seed data
│   └── fixtures/ideas_seed.json   # the 18 ideas extracted from index.html
└── ventures/         # saved business plans per user
```
