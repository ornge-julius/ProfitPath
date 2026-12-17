# ProfitPath

Options trading journal. React (CRA) frontend plus one Python API endpoint, both on Supabase and deployed together on Vercel. See `README.md` for features, routes and the full API reference.

## Layout
- `app/` is the Vercel Root Directory. Everything deployed lives here.
- `app/src/`: React 18 app in plain JavaScript (JSX, no TypeScript), Tailwind, Recharts. Talks to Supabase directly via `src/supabaseClient.js`.
- `app/api/trades.py`: FastAPI trade ingest endpoint, `POST /api/trades`. Vercel turns every `.py` file in `app/api/` into a function.
- `app/server_tests/`: pytest tests for the API. Keep tests out of `app/api/` or Vercel deploys them as functions.
- `transform_trades.py` (repo root): one-off script that turns a Robinhood CSV into rows for the `trades` table. Not deployed.
- `apps/` (repo root, untracked): old build output. Not part of the app.

## Commands
- Frontend: `cd app && npm install && npm start` (dev), `npm run build`, `npm test`.
- API tests: `cd app && pip install -r requirements.txt -r server_tests/requirements-dev.txt && pytest server_tests`.
- API locally: `cd app && uvicorn api.trades:app --reload` (install `uvicorn` first), or `vercel dev`.
- Docker: `docker compose up --build -d` from the repo root. `web` (nginx + React build) is on `http://localhost`. `api` (`app/Dockerfile.api`, uvicorn with `--reload`, `app/api` mounted) is on `http://localhost:8001/api/trades`. Host port 8001 because 8000 is often taken on this machine.

## Env vars
`REACT_APP_SUPABASE_URL`, `REACT_APP_SUPABASE_ANON_KEY`, `REACT_APP_DEMO_USER_ID`, `REACT_APP_DEMO_AUTH_USER_ID`. The API reuses the two Supabase vars at runtime, so it needs no config of its own.

## Data conventions
- `trades.position_type`: `1` = CALL, `2` = PUT (`getTradeTypeNumber` in `app/src/utils/calculations.js`). The UI ignores other values. `transform_trades.py` still writes `0` for puts, so fix that before using it again.
- `trades.result`: `1` = WIN, `0` = LOSS.
- `profit` = `(exit_price - entry_price) * 100 * quantity` (`calculateProfit`). Imported trades can carry their own profit that includes fees.
- `account_id` and `user_id` are UUIDs. Supabase RLS scopes rows to the logged-in user.

## Trade ingest API rules
- Auth is a Supabase user access token (`Authorization: Bearer <jwt>`). The insert runs as that user under RLS. Never add the service-role key.
- Request models use `extra="forbid"`. Keep it, so bad agent payloads fail loudly.
- `user_id` and `account_id` are set on the server, never taken from each trade.
- A batch is one insert, so it is all or nothing. Keep it that way.
- Python on Vercel is 3.12, but keep the code working on 3.9 (use `Optional[...]`, not `X | None`).
