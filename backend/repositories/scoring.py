"""목표일이 지난 방향 예측을 실제 종가와 맞춰 실전 성적을 낸다."""

from collections.abc import Sequence
from datetime import date
from decimal import Decimal

from sqlalchemy import and_, cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.types import Date

from models import AiPrediction, StockDailyCandle
from prediction.writer import DOWN_THRESHOLD, UP_THRESHOLD


async def settled_direction_rows(
    session: AsyncSession,
    *,
    symbol: str | None = None,
    model_name: str = "lightgbm_dir_5d",
    as_of: date | None = None,
    limit: int = 500,
) -> Sequence[dict]:
    """기준일 종가와 목표일 종가가 모두 있는 방향 예측."""
    base_day = cast(func.timezone("Asia/Seoul", AiPrediction.time), Date)
    base = (
        select(
            StockDailyCandle.symbol.label("symbol"),
            cast(func.timezone("Asia/Seoul", StockDailyCandle.time), Date).label("day"),
            StockDailyCandle.close_price.label("close_price"),
        ).subquery()
    )
    target = (
        select(
            StockDailyCandle.symbol.label("symbol"),
            cast(func.timezone("Asia/Seoul", StockDailyCandle.time), Date).label("day"),
            StockDailyCandle.close_price.label("close_price"),
        ).subquery()
    )
    stmt = (
        select(
            AiPrediction.symbol,
            AiPrediction.model_name,
            AiPrediction.time,
            AiPrediction.target_date,
            AiPrediction.direction_signal,
            AiPrediction.win_probability,
            base.c.close_price.label("base_close"),
            target.c.close_price.label("target_close"),
        )
        .join(base, and_(base.c.symbol == AiPrediction.symbol, base.c.day == base_day))
        .join(
            target,
            and_(target.c.symbol == AiPrediction.symbol, target.c.day == AiPrediction.target_date),
        )
        .where(AiPrediction.model_name == model_name)
        .where(AiPrediction.direction_signal.in_(("up", "down", "flat")))
        .order_by(AiPrediction.target_date.desc(), AiPrediction.symbol)
        .limit(limit)
    )
    if symbol:
        stmt = stmt.where(AiPrediction.symbol == symbol)
    if as_of is not None:
        stmt = stmt.where(AiPrediction.target_date <= as_of)
    return [dict(row._mapping) for row in await session.execute(stmt)]


def _realized_up(base_close: Decimal, target_close: Decimal) -> bool:
    return target_close > base_close


def _direction_hit(direction: str, realized_up: bool) -> bool | None:
    if direction == "flat":
        return None
    if direction == "up":
        return realized_up
    if direction == "down":
        return not realized_up
    return None


def summarize_settled(rows: Sequence[dict]) -> dict:
    hits = 0
    n_dir = 0
    confident_hits = 0
    confident_n = 0
    brier_sum = 0.0
    brier_n = 0
    for row in rows:
        realized = _realized_up(row["base_close"], row["target_close"])
        hit = _direction_hit(row["direction_signal"], realized)
        if hit is not None:
            n_dir += 1
            if hit:
                hits += 1
        prob = row["win_probability"]
        if prob is None:
            continue
        p = float(prob)
        y = 1.0 if realized else 0.0
        brier_sum += (p - y) ** 2
        brier_n += 1
        if hit is not None and (p >= UP_THRESHOLD or p <= DOWN_THRESHOLD):
            confident_n += 1
            if hit:
                confident_hits += 1
    return {
        "n_settled": len(rows),
        "n_directional": n_dir,
        "hit_rate": (hits / n_dir) if n_dir else None,
        "confident_n": confident_n,
        "confident_hit_rate": (confident_hits / confident_n) if confident_n else None,
        "brier": (brier_sum / brier_n) if brier_n else None,
    }
