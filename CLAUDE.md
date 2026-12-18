# ProfitPath

Options trading journal. Two independent apps in one repo, both on Supabase: a React frontend and a FastAPI backend. Each has its own Dockerfile, env file and Vercel project. See `README.md` for features, routes, the API reference and deployment.

## Layout
- `frontend/`: React 18 (CRA) in plain JavaScript (JSX, no TypeScript), Tailwind, Recharts. Talks to Supabase directly via `src/supabaseClient.js`. Never calls the backend. Vercel project Root Directory = `frontend`.
- `backend/`: FastAPI trade ingest API. `trades.py` holds the app and `POST /api/trades`. Request models live in `models/` (one class per file). Vercel only auto-detects files like `main.py`, so `pyproject.toml` sets `[tool.vercel] entrypoint = "trades:app"`. No `vercel.json`. Vercel project Root Directory = `backend`.
- `backend/tests/`: pytest tests. `backend/pytest.ini` puts `backend/` on the import path.
- `docker-compose.yml` (repo root): runs `frontend` and `backend` together.
- `transform_trades.py` (repo root): one-off script that turns a Robinhood CSV into rows for the `trades` table. Not deployed.
- `apps/` (repo root, untracked): old build output. Not part of the app.

## Commands
- Frontend: `cd frontend && npm install && npm start` (dev), `npm run build`, `npm test`.
- Backend tests: `cd backend && pip install -r requirements.txt -r requirements-dev.txt && pytest`.
- Backend locally without Docker: `cd backend && pip install uvicorn && set -a; source .env; set +a; uvicorn trades:app --reload`.
- Docker: `docker compose up --build -d` from the repo root. Frontend (nginx) on `http://localhost`. Backend (uvicorn `--reload`, `backend/` mounted) on `http://localhost:8001/api/trades`. Host port 8001 because 8000 is often taken on this machine.

## Env vars
- `frontend/.env`: `REACT_APP_SUPABASE_URL`, `REACT_APP_SUPABASE_ANON_KEY`, `REACT_APP_DEMO_USER_ID`, `REACT_APP_DEMO_AUTH_USER_ID`, idle timeout values. Baked into the bundle at build time, including the Docker build, which reads `frontend/.env` inside the image.
- `backend/.env` (template: `backend/.env.example`): `SUPABASE_URL`, `SUPABASE_ANON_KEY`, optional `DEFAULT_ACCOUNT_ID` (used when a request leaves out `account_id`). Read at runtime. Real ids belong here or in Vercel env vars, never in code, tests or docs.
- The root `.env` holds placeholders only. Nothing reads it, and it is not tracked.
- The repo is public. The root `.gitignore` ignores `.env` and `.env.*` at any depth, and only `.env.example` files are committed. Never commit real values, and never use `git add -f` on an env file.

## Deployment (Vercel)
- Two Vercel projects from this repo: Root Directory `frontend` (CRA) and Root Directory `backend` (FastAPI, auto-detected). Neither uses `vercel.json`.
- Backend Vercel env vars: `SUPABASE_URL`, `SUPABASE_ANON_KEY`. Frontend Vercel env vars: the `REACT_APP_*` values.
- Preview deployments sit behind Vercel Authentication by default, so API calls to a preview URL get a Vercel 401 or login page, not FastAPI. FastAPI errors are JSON with `detail`.

## Data conventions
- `trades.position_type`: `1` = CALL, `2` = PUT (`getTradeTypeNumber` in `frontend/src/utils/calculations.js`). The UI ignores other values. `transform_trades.py` still writes `0` for puts, so fix that before using it again.
- `trades.result`: `1` = WIN, `0` = LOSS.
- `profit` = `(exit_price - entry_price) * 100 * quantity` (`calculateProfit`). Imported trades can carry their own profit that includes fees.
- `account_id` and `user_id` are UUIDs. Supabase RLS scopes rows to the logged-in user.

## Trade ingest API rules
- Auth is a Supabase user access token (`Authorization: Bearer <jwt>`). The insert runs as that user under RLS. Never add the service-role key.
- Request models use `extra="forbid"`. Keep it, so bad agent payloads fail loudly.
- `user_id` and `account_id` are set on the server, never taken from each trade. `trades.user_id` references `users.id`, not the auth id, so the API reads it from `accounts.user_id` for an account whose `auth_user_id` matches the token. No match returns 404.
- A batch is one insert, so it is all or nothing. Keep it that way.
- Python on Vercel is 3.12, but keep the code working on 3.9 (use `Optional[...]`, not `X | None`).
