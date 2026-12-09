from pydantic import BaseModel


class LiveScoreOut(BaseModel):
    model_name: str
    symbol: str | None
    n_settled: int
    n_directional: int
    hit_rate: float | None
    confident_n: int
    confident_hit_rate: float | None
    brier: float | None
