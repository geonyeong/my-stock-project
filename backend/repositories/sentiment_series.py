from datetime import date, timedelta

from sqlalchemy import cast, func, select
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy.types import Date

from models import NewsSentiment


async def daily_sentiment(session: AsyncSession, symbol: str, days: int = 60) -> list[dict]:
    day = cast(func.timezone("Asia/Seoul", NewsSentiment.time), Date).label("day")
    start = date.today() - timedelta(days=days)
    stmt = (
        select(
            day,
            func.avg(NewsSentiment.sentiment_score).label("sentiment_mean"),
            func.count().label("news_count"),
        )
        .where(NewsSentiment.symbol == symbol)
        .where(day >= start)
        .group_by(day)
        .order_by(day)
    )
    return [dict(row._mapping) for row in await session.execute(stmt)]
