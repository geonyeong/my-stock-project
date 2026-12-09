"""목표일이 지난 LightGBM 예측을 실제 종가와 맞춰 로그로 남긴다.

실행 예:
  docker compose exec backend python -m prediction.score_live
  docker compose exec backend python -m prediction.score_live --symbol 005930
"""

import argparse
import asyncio
import logging

from core.logging import setup_logging
from db.session import SessionLocal, engine
from prediction.calendar import last_completed_krx_session
from repositories import scoring as scoring_repo

logger = logging.getLogger(__name__)
DEFAULT_MODEL = "lightgbm_dir_5d"


def _parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="실전 예측 성적")
    parser.add_argument("--symbol", help="종목 코드. 생략하면 전체")
    parser.add_argument("--model", default=DEFAULT_MODEL)
    return parser.parse_args()


async def main() -> None:
    args = _parse_args()
    as_of = last_completed_krx_session()
    try:
        async with SessionLocal() as session:
            rows = await scoring_repo.settled_direction_rows(
                session, symbol=args.symbol, model_name=args.model, as_of=as_of
            )
            summary = scoring_repo.summarize_settled(rows)
        logger.info(
            "실전 성적 model=%s symbol=%s as_of=%s settled=%d directional=%d hit=%.3f confident_n=%d confident_hit=%.3f brier=%s",
            args.model,
            args.symbol or "*",
            as_of,
            summary["n_settled"],
            summary["n_directional"],
            summary["hit_rate"] if summary["hit_rate"] is not None else float("nan"),
            summary["confident_n"],
            summary["confident_hit_rate"] if summary["confident_hit_rate"] is not None else float("nan"),
            f"{summary['brier']:.4f}" if summary["brier"] is not None else "n/a",
        )
    finally:
        await engine.dispose()


if __name__ == "__main__":
    setup_logging()
    asyncio.run(main())
