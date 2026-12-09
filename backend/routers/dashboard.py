from fastapi import APIRouter, Depends
from sqlalchemy.ext.asyncio import AsyncSession

from core.holdings import load_holdings
from db.session import get_session
from prediction.calendar import last_completed_krx_session
from repositories import dashboard as dashboard_repo
from schemas.common import ApiResponse, ok
from schemas.dashboard import DashboardSummaryOut

router = APIRouter(tags=["dashboard"])


@router.get("/dashboard/summary", response_model=ApiResponse[DashboardSummaryOut])
async def dashboard_summary(session: AsyncSession = Depends(get_session)):
    expected = last_completed_krx_session()
    data = await dashboard_repo.dashboard_summary(session, expected, load_holdings())
    return ok(DashboardSummaryOut.model_validate(data))
