from datetime import date
from decimal import Decimal

from fastapi import APIRouter, Depends, Query
from pydantic import BaseModel
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_session
from repositories import news as news_repo
from repositories import sentiment_series as sentiment_repo
from schemas.common import ApiResponse, ok
from schemas.news import NewsOut

router = APIRouter(prefix="/news", tags=["news"])


class SentimentDayOut(BaseModel):
    day: date
    sentiment_mean: Decimal
    news_count: int


@router.get("", response_model=ApiResponse[list[NewsOut]])
async def list_news(
    symbol: str | None = Query(None, max_length=20),
    limit: int = Query(30, ge=1, le=200),
    session: AsyncSession = Depends(get_session),
):
    rows = await news_repo.list_news(session, symbol, limit)
    return ok([NewsOut.model_validate(r) for r in rows])


@router.get("/sentiment-daily", response_model=ApiResponse[list[SentimentDayOut]])
async def sentiment_daily(
    symbol: str = Query(..., max_length=20),
    days: int = Query(60, ge=7, le=180),
    session: AsyncSession = Depends(get_session),
):
    rows = await sentiment_repo.daily_sentiment(session, symbol, days)
    return ok([SentimentDayOut.model_validate(row) for row in rows])
