"""개인 보유 종목 북마크. 공개 쓰기 API 없이 로컬 파일만 읽는다."""

import json
from pathlib import Path

# backend/core/holdings.py -> repo root
HOLDINGS_PATH = Path(__file__).resolve().parents[2] / "holdings.json"


def load_holdings() -> set[str]:
    if not HOLDINGS_PATH.is_file():
        return set()
    raw = json.loads(HOLDINGS_PATH.read_text())
    if isinstance(raw, dict):
        symbols = raw.get("symbols", [])
    elif isinstance(raw, list):
        symbols = raw
    else:
        return set()
    return {str(s) for s in symbols}
