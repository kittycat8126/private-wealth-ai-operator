# Document review tool (Milestone 1, local only)

Read-only AI document extraction for family workspaces. Server-rendered Django, PostgreSQL 17 with row-level
security. Local machine only; synthetic data only; no real LLM provider.

## Set up (Windows, from the repo root)

```powershell
# 1. Python 3.13 virtual environment (already present at .venv; to recreate:)
python -m venv .venv
.\.venv\Scripts\python -m pip install -r requirements.txt

# 2. Settings: copy .env.example to .env and change the passwords (never commit .env)
copy .env.example .env

# 3. Database (PostgreSQL in Docker on 127.0.0.1:5433)
docker compose --env-file .env up -d

# 4. Create tables as the OWNER role (DDL, row-level security, grants)
$env:DB_MODE="owner"; .\.venv\Scripts\python manage.py migrate; Remove-Item Env:DB_MODE

# 5. Demo workspace and users (fake passwords are printed once). Owner role only: the app role cannot write
#    users or memberships.
$env:DB_MODE="owner"; .\.venv\Scripts\python manage.py create_demo_workspace; Remove-Item Env:DB_MODE

# 6. Run the server as the non-owner APP role (row-level security applies)
.\.venv\Scripts\python manage.py runserver 127.0.0.1:8000
```

Open http://127.0.0.1:8000/ and sign in with a demo user. Upload a PDF; a synthetic one can be generated with
`extraction_core.synthetic.make_capital_call_pdf()`.

`DB_MODE=owner|app` (default `app`) selects which database role Django uses. Migrations and user/workspace/membership provisioning need `owner`; the running app is read-only on those tables.

Hosted deployments set `DJANGO_PRODUCTION=1` (secure cookies, HSTS, SSL redirect, DEBUG off) plus `DJANGO_ALLOWED_HOSTS` and `DJANGO_CSRF_TRUSTED_ORIGINS`.

## Tests

```powershell
.\.venv\Scripts\python -m pytest
```

pytest-django creates a throwaway database `test_wealthops` as the owner role (the Docker owner can create
databases). Tests that need row-level security switch the session to the app role with `SET ROLE`, so the
queries really run as the non-owner role. The extraction_core package has its own tests under
`extraction_core/tests` (run `python -m pytest extraction_core/tests`).

See `docs/engineering/m1-backend-notes.md` for design notes and known limits.

## Real provider (Anthropic) and the live smoke test

Default is `EXTRACTION_PROVIDER=fake` (no network). To use the Anthropic first-party API (D-024: masked text only,
synthetic or own_family workspaces only, third_party always refused) put these in `.env` yourself (never paste the key in chat):

```
EXTRACTION_PROVIDER=anthropic
ANTHROPIC_API_KEY=...            # workspace-scoped key with a hard spend limit (see docs/ai/provider-diligence-2026-10-13.md)
ANTHROPIC_MODEL=claude-haiku-5-5 # optional; this is the pinned default
LLM_MAX_CALLS_PER_DAY=50         # optional
```

An own_family workspace additionally needs a non-empty `data/consent_register.txt` (the `data/` folder is gitignored).
Kill switch: `EXTRACTION_LLM_DISABLED=1`. One real call on one PDF:

```powershell
.\.venv\Scripts\python manage.py live_smoke --workspace <workspace-uuid> --pdf <path-to.pdf>
```

It prints field keys, statuses, flags and pages; values and quotes are printed only for synthetic workspaces.
It exits non-zero on any failure. Its calls are not counted toward the daily cap.
