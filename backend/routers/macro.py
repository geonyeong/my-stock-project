from fastapi import APIRouter, Depends, Query
from sqlalchemy import select
from sqlalchemy.ext.asyncio import AsyncSession

from collectors.rates.series import RATE_SERIES
from db.session import get_session
from models import MacroDailyRate
from schemas.common import ApiResponse, ok
from schemas.macro import RatePointOut

router = APIRouter(prefix="/macro", tags=["macro"])


@router.get("/rates", response_model=ApiResponse[list[RatePointOut]])
async def list_rates(
    limit: int = Query(90, ge=1, le=500),
    session: AsyncSession = Depends(get_session),
):
    codes = [s.code for s in RATE_SERIES]
    stmt = (
        select(MacroDailyRate)
        .where(MacroDailyRate.series_code.in_(codes))
        .order_by(MacroDailyRate.time.desc())
        .limit(limit * len(codes))
    )
    rows = list(await session.scalars(stmt))
    rows.sort(key=lambda r: (r.time, r.series_code))
    return ok([RatePointOut.model_validate(r) for r in rows])
