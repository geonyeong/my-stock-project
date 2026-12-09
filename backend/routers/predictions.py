from fastapi import APIRouter, Depends, HTTPException, Query
from sqlalchemy.ext.asyncio import AsyncSession

from db.session import get_session
from prediction.calendar import last_completed_krx_session
from prediction.lightgbm_model import load_evaluation
from repositories import predictions as predictions_repo
from repositories import scoring as scoring_repo
from repositories import stocks as stocks_repo
from schemas.common import ApiResponse, ok
from schemas.prediction import PredictionOut, WalkForwardOut
from schemas.scoring import LiveScoreOut

router = APIRouter(prefix="/predictions", tags=["predictions"])


@router.get("/score", response_model=ApiResponse[LiveScoreOut])
async def prediction_score(
    symbol: str | None = Query(None),
    model: str = Query("lightgbm_dir_5d"),
    session: AsyncSession = Depends(get_session),
):
    as_of = last_completed_krx_session()
    rows = await scoring_repo.settled_direction_rows(session, symbol=symbol, model_name=model, as_of=as_of)
    summary = scoring_repo.summarize_settled(rows)
    return ok(LiveScoreOut(model_name=model, symbol=symbol, **summary))


@router.get("/{symbol}", response_model=ApiResponse[list[PredictionOut]])
async def list_latest_predictions(symbol: str, session: AsyncSession = Depends(get_session)):
    if await stocks_repo.get_stock(session, symbol) is None:
        raise HTTPException(status_code=404, detail="종목을 찾을 수 없습니다.")
    rows = await predictions_repo.list_latest_predictions(session, symbol)
    payloads = [PredictionOut.model_validate(row) for row in rows]
    cached: dict[str, WalkForwardOut | None] = {}
    for item in payloads:
        if not item.model_name.startswith("lightgbm"):
            continue
        if item.model_name not in cached:
            summary = load_evaluation(item.model_name)
            cached[item.model_name] = WalkForwardOut.model_validate(summary) if summary else None
        item.evaluation = cached[item.model_name]
    return ok(payloads)
