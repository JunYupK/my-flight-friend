# Flight Friend — 국내선(김포 출발·Naver 국내선) 지원 설계

- 작성일: 2026-12-15
- 상위 설계: `docs/superpowers/specs/2026-09-28-flight-friend-v2-design.md`, `docs/superpowers/specs/2026-09-30-flight-friend-m2-naver-design.md`
- 상태: 합의 완료, 구현 계획 대기

## 1. 배경과 목표

제주(CJU) Trip에서 Naver 스냅샷이 매번 `error`로 저장된다. 원인은 두 가지다.

1. Naver 어댑터가 국제선 검색 API만 호출한다. 국내 공항끼리는 Naver가
   `HTTP 400 "Invalid request: All routes are domestic airports"`로 거절한다.
2. 출발지가 `config.ORIGIN = "ICN"`으로 고정이다. 제주 항공편은 대부분 김포 출발이고,
   인천→제주 직항은 하루 1편 수준이다 (2027-01-13 실측: 제주항공 7C 167 하나).
   전 세계 공항 검색(#68)이 국내 공항 15곳을 걸러내지 않아 인천·김포도 목적지로 고를 수 있다.

**목표:** 제주 여행을 이 서비스로 추적할 수 있게 한다.

성공 기준:

1. 김포→제주 Trip을 만들면 한 run에서 GF 3건(가는 편·오는 편·왕복) + Naver 2건(가는 편·오는 편)
   스냅샷이 `ok`로 저장된다.
2. 같은 항공편의 GF·Naver 가격이 한 카드로 합쳐진다.
3. Naver 국내선 카드 할인 운임이 조건부 요금으로 표시된다.
4. 기존(인천 출발 해외) Trip의 동작·화면은 바뀌지 않는다.

범위 밖: 국내 공항 전체 출발지(부산·대구 등), 출발지 변경(생성 후), Naver 국내선 항공편 단위 예약 딥링크,
Naver 국내선 왕복 운임.

## 2. 결정 사항 요약

| # | 결정 | 근거 |
|---|---|---|
| D1 | 출발 공항은 Trip 생성 시 **인천·김포 중 선택** (기본 인천) | 사용자 결정. 제주는 김포가 필수, 김포→하네다 등도 덤으로 가능 |
| D2 | 출발지·목적지는 생성 후 변경 불가 | 노선이 바뀌면 가격 이력이 섞인다 (목적지와 같은 규칙) |
| D3 | 목적지가 ICN·GMP이면 거절, 화면 목록에서도 제외 | 인천↔김포 노선은 없다 |
| D4 | Naver 국내선은 **기존 Naver 어댑터 안에서 분기** (별도 제공자 아님) | 사용자 결정. 화면·비교·운영 통계에서 Naver가 하나로 유지 |
| D5 | 국내선 판정: 두 공항이 모두 국내 공항 목록(15곳)에 있으면 국내선 | 명시적 목록. Naver 오류 문구에 의존하지 않음 |
| D6 | Naver 국내선은 **왕복 호출을 하지 않는다**. GF 왕복은 국내선도 유지 | 국내선은 편도 2장으로 판매. GF 국내선 왕복은 실측 정상(71건) |
| D7 | 호출 목록은 domain 함수 하나가 정하고, worker와 진행 칩 화면이 함께 쓴다 | 국내선 Trip에 영원히 도는 칩·실패 칩이 생기지 않게 |
| D8 | Naver 국내선 예약·검색 링크는 날짜 검색 페이지 | 국내선은 항공편 단위 딥링크 없음 (M2 P5와 같은 처리) |
| D9 | 국내선 코드셰어(`opCode`가 있고 판매 항공사와 다름)는 버린다 | M2 D3과 같은 규칙. 실측: 대한항공 KE 51xx(진에어 운항) 7편 |

## 3. 사전 조사 (2026-12-14, 로컬에서 실측)

| | 김포 → 제주 | 인천 → 제주 |
|---|---|---|
| GF (기존 코드 그대로) | `ok` 72편, 9.4초. 왕복 `ok` 71건 | `ok` 7건 — 직항 1편, 나머지는 해외 경유 30~40만 원 |
| Naver 국제선 API | `400 All routes are domestic airports` | 같음 |
| Naver 국내선 API | 201 SSE, 83편(좌석 등급별 284건). 차단 없음 | 3건 |

Naver 국내선 API (`POST https://flight-api.naver.com/flight/domestic/searchFlights`, 헤더는 국제선과 동일).
Naver 웹(`flight.naver.com/flights/domestic/GMP-CJU-20270113?adult=1&fareType=YC`)이 보내는 본문:

```json
{"type":"domestic","device":"pc","fareType":"YC",
 "itineraries":[{"departureAirport":"GMP","arrivalAirport":"CJU","departureDate":"20270113"}],
 "person":{"adult":1,"child":0,"infant":0},"tripType":"OW",
 "flightFilter":{"filter":{"type":"departure"},"limit":50,"skip":0,
                 "sort":{"segment.departure.time":1,"minFare":1}},
 "initialRequest":true}
```

- `limit` 50·200이면 잘린다 (김포→제주 284건). `limit: 1000`이면 한 번에 전부 온다.
- 응답: SSE `data:` 줄마다 `{status, flights}`. 마지막 줄이 `status.isComplete: true`인 완성본.
- `flights[]` 한 건 = (항공편 × 좌석 등급). `segment`에 `airlineCode`, `opCode`, `flightNumber`,
  `departure/arrival.{airportCode, date, time("HHMM")}`, `flightDuration`(분). 국내선은 항상 단일 구간.
- `fares[]`: `adultTotalFare`(무조건 총액), 일부에 `discountFare.adultDiscountFare`(할인 후 총액)와
  `discountFare.discountInfo.cardType.name`(예: "KB국민 체크카드").
- `status.airlinesCodeMap`: 항공사 코드 → 한국어 이름.

## 4. 백엔드

### 4.1 출발지 (`worker.py`, `api/main.py`, `repo.py`)

- worker는 `config.ORIGIN` 대신 `trip.origin`으로 호출한다. `trips.origin` 컬럼은 이미 있다 (기본 'ICN') →
  **스키마 변경 없음**. 기존 Trip은 모두 ICN이라 동작 불변.
- `TripCreate`에 `origin: Literal["ICN", "GMP"] = "ICN"`. 목적지가 ICN·GMP면 422.
  `repo.create_trip`에 `origin` 인자(기본 'ICN')를 추가해 저장한다. `TripPatch`는 그대로 (출발지·목적지 변경 불가).
- `config.ORIGIN`은 기본값으로만 남긴다.

### 4.2 국내 공항 (`config.py`)

- `DOMESTIC_AIRPORTS: frozenset[str]` — 공항 목록 JSON에서 국가가 "대한민국"인 15곳
  (CJJ CJU GMP HIN ICN KPO KUV KWJ MWX PUS RSU TAE USN WJU YNY).
- `ORIGINS = ("ICN", "GMP")`.
- `is_domestic(a, b)`: 둘 다 `DOMESTIC_AIRPORTS`에 있으면 True. 위치는 `config.py`
  (providers·domain 양쪽에서 import, 레이어 규칙 위반 없음).

### 4.3 Naver 어댑터 (`providers/naver.py`)

- `search_oneway(client, dep, arr, date_)`: `is_domestic(dep, arr)`이면 국내선 경로, 아니면 기존 국제선 경로(무변경).
- `_post_search`는 API 주소를 인자로 받는다. SSE 수신·상태 판정(403/429 → blocked, 4xx/5xx → error,
  `data:` 없음·JSON 아님 → blocked)은 국내선도 그대로 쓴다.
- `_domestic_body(dep, arr, date_)`: §3 본문에서 `limit`만 1000.
- `build_domestic_search_url(dep, arr, date_)`:
  `https://flight.naver.com/flights/domestic/{dep}-{arr}-{YYYYMMDD}?adult=1&fareType=YC`.
- `_domestic_to_legs(snapshot, dep, arr, date_) -> list[LegQuote]`:
  1. `segment`의 출발·도착 공항이 `dep`·`arr`와 다르거나, 시각이 HHMM이 아니거나,
     `opCode`가 있고 `airlineCode`와 다르면(코드셰어) 버린다.
  2. `segment.segmentId`로 묶는다 (좌석 등급별 중복 제거).
  3. 가격 = 묶음 안 모든 `fares[].adultTotalFare`의 최솟값.
  4. 조건부 = 모든 `discountFare.adultDiscountFare`의 최솟값이 가격보다 낮을 때만.
     라벨 = 그 운임의 `cardType.name`, 조건부 링크 = 검색 페이지.
  5. `flight_key(date_, dep, arr, dep_time, arr_time, 0, airlineCode)` — GF와 같은 형식이라 병합이 그대로 동작.
     편명 `"{airlineCode} {flightNumber}"`(앞자리 0 제거), `duration_min = flightDuration`, `stops = 0`,
     항공사 이름은 `status.airlinesCodeMap`, 없으면 코드.
  6. `booking_url = search_url = build_domestic_search_url(...)`.
  7. 가격순 정렬.
- 결과 판정: 국제선과 같다 (항공편 없음 → `empty`, 있으면 `ok`).
  미완료 메모: `status.isComplete`가 False면 `"partners {completePartnerCount}/{availablePartnerCount}"`.
- `search_roundtrip`은 변경 없음 (국내선이면 호출되지 않는다, §4.4).

### 4.4 호출 계획 (`domain/schedule.py`)

```python
@dataclass(frozen=True)
class PlannedCall:
    provider: str
    kind: Literal["oneway", "roundtrip"]
    direction: Literal["out", "in"] | None

def planned_calls(origin: str, destination: str, providers: Sequence[str]) -> list[PlannedCall]:
    """제공자마다 가는 편·오는 편·왕복. 국내선이면 naver 왕복은 뺀다."""
```

- worker `_execute`는 이 목록대로 plan·factory를 만든다 (방향 out = origin→destination, out_date;
  in = destination→origin, ret_date; roundtrip = origin→destination). 시간 초과 기록도 이 plan 기준.
- `run_view`에 `"calls": [{"provider", "kind", "direction"}]`를 추가한다. run의 Trip에서 계산.
- 가격 계산은 변경 없음: `partial`은 편도만 보고, 왕복 참고가는 왕복 스냅샷이 없으면 생략하는 구조다.

### 4.5 API 응답

- 대시보드 목록 항목(`trip_list_item`)에 `origin` 추가 (상세 `trip_view`에는 이미 있음).
- run 응답에 `calls` (§4.4).

## 5. 화면

- **새 Trip** (`NewTrip.tsx`): 목적지 위에 "출발" 토글(인천 / 김포, 기본 인천). 요청에 `origin`.
  목적지 검색 목록에서 ICN·GMP 제외 (`DestinationCombobox`).
- **출발지 표시**: `origin`이 GMP일 때만 "김포 출발"을 작게 덧붙인다 — 대시보드 카드, Trip 상세 헤더,
  설정 시트 요약 줄. 인천 출발은 지금과 동일.
- **진행 칩** (`RunProgress.tsx`): run 응답의 `calls`를 그대로 그린다 (화면이 제공자 × 3칸을 만들지 않음).
- `types.ts`: `TripCreateInput.origin`, 목록 항목 `origin`, run `calls`.

## 6. 테스트와 확인

- fixture: 2026-12-14 실측 응답을 줄여 저장 — 김포→제주(좌석 등급 중복·코드셰어 포함),
  인천→제주(할인 운임 포함). `tests/fixtures/` 기존 Naver fixture 옆.
- `providers/naver` 국내선 파서: 좌석 등급 묶기·최저가, 조건부(더 쌀 때만), 코드셰어 제외,
  공항 불일치 제외, `flight_key` 형식, 빈 응답 → `empty`.
- 분기: 국내선이면 국내선 주소·본문, 해외면 국제선 주소 (가짜 `httpx` transport).
- `planned_calls`: 해외 → 6건, 국내선 → 5건(naver 왕복 없음).
- worker: 국내선 Trip run에서 naver 왕복 스냅샷 없음, 호출 인자의 출발지가 `trip.origin`.
- API: origin 저장·기본값 ICN·잘못된 값 422·목적지 ICN/GMP 422, 목록 항목 `origin`, run `calls`.
- 화면: `npm run build`. `dev_seed.py`에 김포→제주 Trip 추가 후 `ui_snap.py`로 출발 토글·"김포 출발" 표시·
  모바일 가로 넘침 확인.
- 실측: 로컬 worker로 김포→제주 run 1회 — GF·Naver 같은 편 병합 확인.

## 7. 리스크

| # | 리스크 | 대응 |
|---|---|---|
| R1 | Naver 국내선 API가 OCI(데이터센터 IP)에서 막힐 수 있음 (로컬은 차단 없음) | 기존 blocked 판정·운영 알림이 그대로 잡는다. 배포 후 첫 run 확인 |
| R2 | `limit: 1000`을 Naver가 나중에 제한 | 284건 < 1000. 잘리면 `skip` 페이지네이션 추가 (확인됨: `skip:200`으로 나머지 84건 수신) |
| R3 | 국내선 GF 왕복이 편도 합과 같아 정보가 없음 | 표시만 될 뿐 해가 없다. 필요해지면 `planned_calls`에서 뺀다 |
| R4 | 김포 출발 해외(하네다 등)를 Naver 국제선이 다르게 다룰 수 있음 | 2026-12-15 실측: 김포→하네다 국제선 경로 그대로 `ok` 80편. 변경 불필요 |
