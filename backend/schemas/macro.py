from datetime import datetime
from decimal import Decimal

from pydantic import BaseModel, ConfigDict


class RatePointOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    time: datetime
    series_code: str
    value: Decimal
