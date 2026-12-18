"""ProfitPath backend: trade ingest API at POST /api/trades.

Vercel detects this file as a FastAPI app. Locally it runs with uvicorn (see Dockerfile).
"""

import os
from datetime import datetime
from typing import List, Optional
from uuid import UUID

from fastapi import FastAPI, Header, HTTPException
from pydantic import BaseModel, ConfigDict, Field
from supabase import Client, create_client

app = FastAPI()


class TradeIn(BaseModel):
    # Reject unknown fields so a typo from an agent fails loudly instead of being dropped.
    model_config = ConfigDict(extra="forbid")

    symbol: str = Field(min_length=1)
    position_type: int = Field(ge=1, le=2)  # 1 = call, 2 = put, matching getTradeTypeNumber in frontend/src/utils/calculations.js
    entry_price: float = Field(ge=0)
    exit_price: Optional[float] = Field(default=None, ge=0)
    quantity: int = Field(gt=0)
    entry_date: datetime
    exit_date: Optional[datetime] = None
    option: str = ""
    result: Optional[int] = Field(default=None, ge=0, le=1)  # 0 = loss, 1 = win
    profit: Optional[float] = None
    source: str = "API"
    reasoning: str = ""
    notes: str = ""


class IngestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Optional: falls back to the DEFAULT_ACCOUNT_ID env var, so agents can send only trades.
    account_id: Optional[UUID] = None
    # shortcut: 1000 trades per request keeps one insert inside Vercel's body and time limits, raise it if real imports need more.
    trades: List[TradeIn] = Field(min_length=1, max_length=1000)

open a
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
