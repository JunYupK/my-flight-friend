# flight_friend/config.py

from datetime import timedelta

ORIGIN: str = "ICN"
ORIGINS: tuple[str, str] = ("ICN", "GMP")  # Trip 출발 공항으로 고를 수 있는 곳
# 국내 공항 (공항 목록 JSON에서 국가가 "대한민국"인 곳). 둘 다 여기 있으면 국내선.
DOMESTIC_AIRPORTS: frozenset[str] = frozenset(
    {"CJJ", "CJU", "GMP", "HIN", "ICN", "KPO", "KUV", "KWJ", "MWX", "PUS", "RSU", "TAE", "USN", "WJU", "YNY"}
)
MANUAL_COOLDOWN: timedelta = timedelta(minutes=5)
STUCK_RUN_AFTER: timedelta = timedelta(minutes=10)
RUN_TIMEOUT: timedelta = timedelta(minutes=3)
NEAR_MISS_MIN_PCT: float = 0.10
NEAR_MISS_MIN_KRW: int = 30_000
ALERT_DROP_PCT: float = 0.03
ALERT_DROP_KRW: int = 10_000
MIN_TRACKING_DAYS: int = 3
NAVER_ONEWAY_TIMEOUT: float = 45.0
NAVER_ROUNDTRIP_TIMEOUT: float = 60.0


def is_domestic(a: str, b: str) -> bool:
    return a in DOMESTIC_AIRPORTS and b in DOMESTIC_AIRPORTS
