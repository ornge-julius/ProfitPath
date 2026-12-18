"""ProfitPath backend: trade ingest API at POST /api/trades.

Vercel finds this app through tool.vercel.entrypoint in pyproject.toml. Locally it runs with uvicorn (see Dockerfile).
"""

import os
from typing import Optional
from uuid import UUID

from fastapi import FastAPI, Header, HTTPException
from supabase import Client, create_client

from models import IngestRequest, TradeIn

app = FastAPI()


def get_supabase_client() -> Client:
    url = os.environ["SUPABASE_URL"]
    anon_key = os.environ["SUPABASE_ANON_KEY"]
    return create_client(url, anon_key)


def calculate_profit(entry_price: float, exit_price: float, quantity: int) -> float:
    # Same formula as calculateProfit in frontend/src/utils/calculations.js.
    return (exit_price * 100 - entry_price * 100) * quantity


def build_row(trade: TradeIn, account_id: str, user_id: str) -> dict:
    row = trade.model_dump(mode="json")

    if row["profit"] is None and trade.exit_price is not None:
        row["profit"] = calculate_profit(trade.entry_price, trade.exit_price, trade.quantity)

    # Ownership always comes from the server, never from the payload.
    row["account_id"] = account_id
    row["user_id"] = user_id
    return row


@app.post("/api/trades", status_code=201)
def ingest_trades(request: IngestRequest, authorization: Optional[str] = Header(default=None)):
    if authorization is None or not authorization.startswith("Bearer "):
        raise HTTPException(status_code=401, detail="Missing Bearer token")
    token = authorization.removeprefix("Bearer ").strip()
    if not token:
        raise HTTPException(status_code=401, detail="Missing Bearer token")

    client = get_supabase_client()

    try:
        user_response = client.auth.get_user(token)
    except Exception:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    if user_response is None or user_response.user is None:
        raise HTTPException(status_code=401, detail="Invalid or expired token")
    auth_user_id = user_response.user.id

    # Run the queries as this user so RLS policies apply.
    client.postgrest.auth(token)

    if request.account_id is not None:
        account_id = str(request.account_id)
    else:
        default_account_id = os.environ.get("DEFAULT_ACCOUNT_ID", "").strip()
        if not default_account_id:
            raise HTTPException(status_code=400, detail="account_id is required because DEFAULT_ACCOUNT_ID is not set")
        try:
            account_id = str(UUID(default_account_id))
        except ValueError:
            raise HTTPException(status_code=500, detail="DEFAULT_ACCOUNT_ID is not a valid UUID")

    # trades.user_id references users.id, not the auth id, so take it from the caller's own account.
    # This also stops a caller from writing into an account that is not theirs.
    account_response = (
        client.table("accounts")
        .select("user_id")
        .eq("id", account_id)
        .eq("auth_user_id", auth_user_id)
        .limit(1)
        .execute()
    )
    if not account_response.data:
        raise HTTPException(status_code=404, detail="Account not found")
    user_id = account_response.data[0]["user_id"]

    rows = []
    for trade in request.trades:
        rows.append(build_row(trade, account_id, user_id))

    # One insert call, so the whole batch is written or none of it is.
    try:
        response = client.table("trades").insert(rows).execute()
    except Exception as error:
        raise HTTPException(status_code=400, detail=f"Insert failed: {error}")

    inserted_ids = []
    for inserted_row in response.data:
        inserted_ids.append(inserted_row["id"])

    return {"inserted": len(inserted_ids), "ids": inserted_ids}
