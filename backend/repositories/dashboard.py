"""홈 요약용 종목 스냅샷."""

from datetime import date, datetime, timedelta
from decimal import Decimal
from zoneinfo import ZoneInfo

from sqlalchemy import cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.types import Date

from models import AiPrediction, NewsSentiment, Stock, StockDailyCandle
from repositories import earnings as earnings_repo
from repositories import scoring as scoring_repo

KST = ZoneInfo("Asia/Seoul")
DEFAULT_MODEL = "lightgbm_dir_5d"


async def _latest_candles(session: AsyncSession) -> dict[str, StockDailyCandle]:
    stmt = (
        select(StockDailyCandle)
        .distinct(StockDailyCandle.symbol)
        .order_by(StockDailyCandle.symbol, StockDailyCandle.time.desc())
    )
    return {row.symbol: row for row in await session.scalars(stmt)}


async def _latest_lightgbm(session: AsyncSession) -> dict[str, AiPrediction]:
    latest = (
        select(AiPrediction.symbol, func.max(AiPrediction.time).label("max_time"))
        .where(AiPrediction.model_name == DEFAULT_MODEL)
        .group_by(AiPrediction.symbol)
        .subquery()
    )
    stmt = (
        select(AiPrediction)
        .join(
            latest,
            (AiPrediction.symbol == latest.c.symbol) & (AiPrediction.time == latest.c.max_time),
        )
        .where(AiPrediction.model_name == DEFAULT_MODEL)
    )
    by_symbol: dict[str, AiPrediction] = {}
    for row in await session.scalars(stmt):
        current = by_symbol.get(row.symbol)
        if current is None or row.target_date > current.target_date:
            by_symbol[row.symbol] = row
    return by_symbol


async def _news_tone(session: AsyncSession, days: int = 5) -> dict[str, Decimal]:
    day = cast(func.timezone("Asia/Seoul", NewsSentiment.time), Date)
    start = date.today() - timedelta(days=days)
    stmt = (
        select(NewsSentiment.symbol, func.avg(NewsSentiment.sentiment_score))
        .where(NewsSentiment.symbol.is_not(None))
        .where(day >= start)
        .group_by(NewsSentiment.symbol)
    )
    return {symbol: avg for symbol, avg in await session.execute(stmt) if symbol and avg is not None}


async def dashboard_summary(session: AsyncSession, expected_session: date, holdings: set[str]) -> dict:
    stocks = list(
        await session.scalars(select(Stock).where(Stock.is_active.is_(True)).order_by(Stock.market, Stock.symbol))
    )
    candles = await _latest_candles(session)
    preds = await _latest_lightgbm(session)
    tones = await _news_tone(session)
    upcoming = await earnings_repo.list_upcoming(
        session,
        datetime(expected_session.year, expected_session.month, expected_session.day, tzinfo=KST),
        100,
    )
    next_earn: dict[str, datetime] = {}
    for event in upcoming:
        if event.symbol not in next_earn:
            next_earn[event.symbol] = event.time

    items = []
    for stock in stocks:
        candle = candles.get(stock.symbol)
        pred = preds.get(stock.symbol)
        candle_day = candle.time.astimezone(KST).date() if candle else None
        items.append(
            {
                "symbol": stock.symbol,
                "name": stock.name,
                "market": stock.market,
                "sector": stock.sector,
                "is_holding": stock.symbol in holdings,
                "close_price": candle.close_price if candle else None,
                "flctu_rate": candle.flctu_rate if candle else None,
                "candle_day": candle_day.isoformat() if candle_day else None,
                "candle_stale": candle_day != expected_session if candle_day else True,
                "direction_signal": pred.direction_signal if pred else None,
                "win_probability": pred.win_probability if pred else None,
                "target_date": pred.target_date.isoformat() if pred else None,
                "prediction_time": pred.time.isoformat() if pred else None,
                "news_tone_5d": tones.get(stock.symbol),
                "next_earnings": next_earn[stock.symbol].isoformat() if stock.symbol in next_earn else None,
            }
        )

    items.sort(key=lambda row: (not row["is_holding"], row["symbol"]))
    live_rows = await scoring_repo.settled_direction_rows(session, as_of=expected_session)
    live = scoring_repo.summarize_settled(live_rows)
    return {
        "expected_session": expected_session.isoformat(),
        "items": items,
        "live_score": {"model_name": DEFAULT_MODEL, "symbol": None, **live},
    }
