from datetime import datetime
from typing import Optional

from pydantic import BaseModel, ConfigDict, Field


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
