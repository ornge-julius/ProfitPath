from typing import List, Optional
from uuid import UUID

from pydantic import BaseModel, ConfigDict, Field

from models.trade_in import TradeIn


class IngestRequest(BaseModel):
    model_config = ConfigDict(extra="forbid")

    # Optional: falls back to the DEFAULT_ACCOUNT_ID env var, so agents can send only trades.
    account_id: Optional[UUID] = None
    # shortcut: 1000 trades per request keeps one insert inside Vercel's body and time limits, raise it if real imports need more.
    trades: List[TradeIn] = Field(min_length=1, max_length=1000)
