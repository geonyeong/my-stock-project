from datetime import date
from decimal import Decimal

from pydantic import BaseModel

from schemas.scoring import LiveScoreOut


class DashboardItemOut(BaseModel):
    symbol: str
    name: str
    market: str
    sector: str | None
    is_holding: bool
    close_price: Decimal | None
    flctu_rate: Decimal | None
    candle_day: date | None
    candle_stale: bool
    direction_signal: str | None
    win_probability: Decimal | None
    target_date: date | None
    prediction_time: str | None
    news_tone_5d: Decimal | None
    next_earnings: str | None


class DashboardSummaryOut(BaseModel):
    expected_session: date
    items: list[DashboardItemOut]
    live_score: LiveScoreOut
