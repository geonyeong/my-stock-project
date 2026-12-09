from pydantic import BaseModel


class PipelineStatusOut(BaseModel):
    status: str
    database: str
    expected_session: str
    latest_rate_day: str | None
    candles: dict[str, str]
    predictions: dict[str, str]
    news: dict[str, str]
    stale_candle_symbols: list[str]
    stale_prediction_symbols: list[str]
    ok: bool
