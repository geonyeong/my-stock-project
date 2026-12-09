from datetime import date, datetime, timedelta
from zoneinfo import ZoneInfo

from prediction.holidays import KRX_CLOSED_DAYS

KST = ZoneInfo("Asia/Seoul")
# 정규장 마감 15:30 이후를 완료 세션으로 본다. 장중 신선도 배너는 전일을 기대한다.
SESSION_COMPLETE_HOUR = 16


def is_krx_session(day: date) -> bool:
    """주말과 등록된 한국거래소 휴장일이 아니면 거래일로 본다."""
    return day.weekday() < 5 and day not in KRX_CLOSED_DAYS


def last_krx_session(on_or_before: date | None = None) -> date:
    """on_or_before(기본 오늘) 이하의 가장 최근 거래일."""
    cursor = on_or_before or date.today()
    while not is_krx_session(cursor):
        cursor -= timedelta(days=1)
    return cursor


def last_completed_krx_session(now: datetime | None = None) -> date:
    """이미 마감한 가장 최근 거래일. 장중이면 전 거래일."""
    current = now.astimezone(KST) if now else datetime.now(KST)
    today = current.date()
    if is_krx_session(today) and current.hour < SESSION_COMPLETE_HOUR:
        return last_krx_session(today - timedelta(days=1))
    return last_krx_session(today)


def trading_days_after(last_day: date, n: int) -> list[date]:
    """last_day 다음 한국거래소 거래일 n 개. 등록된 휴장일은 건너뛴다."""
    found: list[date] = []
    cursor = last_day
    while len(found) < n:
        cursor += timedelta(days=1)
        if is_krx_session(cursor):
            found.append(cursor)
    return found
