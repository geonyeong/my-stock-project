"""수집·예측 as-of 시각. 화면 신선도 배너와 /health 가 쓴다."""

from datetime import date, datetime
from zoneinfo import ZoneInfo

from sqlalchemy import cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.types import Date

from models import AiPrediction, MacroDailyRate, NewsSentiment, Stock, StockDailyCandle

KST = ZoneInfo("Asia/Seoul")


def _to_seoul_date(value: datetime | date | None) -> date | None:
    if value is None:
        return None
    if isinstance(value, datetime):
        return value.astimezone(KST).date()
    return value


async def latest_candle_days(session: AsyncSession) -> dict[str, date]:
    day = cast(func.timezone("Asia/Seoul", StockDailyCandle.time), Date)
    stmt = select(StockDailyCandle.symbol, func.max(day)).group_by(StockDailyCandle.symbol)
    return {symbol: day_value for symbol, day_value in await session.execute(stmt)}


async def latest_prediction_times(session: AsyncSession) -> dict[str, datetime]:
    stmt = (
        select(AiPrediction.symbol, func.max(AiPrediction.time))
        .where(AiPrediction.model_name.like("lightgbm%"))
        .group_by(AiPrediction.symbol)
    )
    return {symbol: when for symbol, when in await session.execute(stmt)}


async def latest_news_times(session: AsyncSession) -> dict[str, datetime]:
    stmt = (
        select(NewsSentiment.symbol, func.max(NewsSentiment.time))
        .where(NewsSentiment.symbol.is_not(None))
        .group_by(NewsSentiment.symbol)
    )
    return {symbol: when for symbol, when in await session.execute(stmt) if symbol}


async def latest_rate_day(session: AsyncSession) -> date | None:
    stmt = select(func.max(MacroDailyRate.time))
    return _to_seoul_date(await session.scalar(stmt))


async def active_symbols(session: AsyncSession) -> list[str]:
    stmt = select(Stock.symbol).where(Stock.is_active.is_(True)).order_by(Stock.symbol)
    return list(await session.scalars(stmt))


async def pipeline_snapshot(session: AsyncSession, expected_session: date) -> dict:
    symbols = await active_symbols(session)
    candles = await latest_candle_days(session)
    predictions = await latest_prediction_times(session)
    news = await latest_news_times(session)
    stale_candles = sorted(s for s in symbols if candles.get(s) != expected_session)
    stale_predictions = sorted(
        s for s in symbols if _to_seoul_date(predictions.get(s)) != expected_session
    )
    rate_day = await latest_rate_day(session)
    return {
        "expected_session": expected_session.isoformat(),
        "latest_rate_day": rate_day.isoformat() if rate_day else None,
        "candles": {s: candles[s].isoformat() for s in symbols if s in candles},
        "predictions": {s: predictions[s].isoformat() for s in symbols if s in predictions},
        "news": {s: news[s].isoformat() for s in symbols if s in news},
        "stale_candle_symbols": stale_candles,
        "stale_prediction_symbols": stale_predictions,
        "ok": len(stale_candles) == 0,
    }
