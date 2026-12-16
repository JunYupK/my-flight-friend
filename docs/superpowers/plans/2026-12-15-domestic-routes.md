# 국내선 지원 (김포 출발 · Naver 국내선) Implementation Plan

> **For agentic workers:** REQUIRED SUB-SKILL: Use superpowers:subagent-driven-development (recommended) or superpowers:executing-plans to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** 김포·인천 중 출발 공항을 골라 Trip을 만들고, 국내선(예: 김포→제주)이면 Naver 국내선 API로 수집해 GF와 같은 화면에서 비교한다.

**Architecture:** 출발지는 이미 있는 `trips.origin` 컬럼을 쓴다 (스키마 변경 없음). Naver 어댑터 안에서 `is_domestic(dep, arr)`로 국내선/국제선 API를 분기한다. 어떤 제공자 호출을 할지는 `domain.schedule.planned_calls` 하나가 정하고, worker와 run 응답(진행 칩)이 함께 쓴다.

**Tech Stack:** Python 3.11, FastAPI, psycopg2, httpx(SSE), pytest; React 18 + TypeScript + Vite.

**Spec:** `docs/superpowers/specs/2026-12-15-domestic-routes-design.md`

## Global Constraints

- 출발 공항은 `"ICN"`·`"GMP"`만. 생략 시 `"ICN"`. 생성 후 변경 불가 (`TripPatch` 무변경).
- 목적지가 `"ICN"`·`"GMP"`이면 422. 화면 목적지 목록에서도 제외.
- 국내 공항 15곳: `CJJ CJU GMP HIN ICN KPO KUV KWJ MWX PUS RSU TAE USN WJU YNY`.
- Naver 국내선 API: `POST https://flight-api.naver.com/flight/domestic/searchFlights`, 헤더는 국제선 `_HEADERS` 그대로, 본문은 spec §3 형식에서 `limit`만 `1000`.
- Naver 국내선 링크(예약·검색·조건부 모두): `https://flight.naver.com/flights/domestic/{dep}-{arr}-{YYYYMMDD}?adult=1&fareType=YC`.
- 국내선이면 naver 왕복 호출 없음. GF 왕복은 유지.
- 기존 인천 출발 Trip의 호출·화면은 그대로 (기존 테스트가 무변경으로 통과해야 한다).
- DB 스키마 변경 없음. 레이어 규칙(`tests/test_architecture.py`) 유지.
- 화면: 인천 출발이면 출발지 문구를 덧붙이지 않는다. 김포 출발이면 "김포 출발".
- 커밋 메시지 끝 트레일러 (모든 커밋):
  ```
  Co-Authored-By: Claude Opus 5.5 <noreply@anthropic.com>
  Claude-Session: https://claude.ai/code/session_018TZu5PpwNWDUsHngMJc4yh
  ```

## Review Focus

1. 소문자·공백 출발지(`"gmp"`, `" GMP"`)나 목록 밖 공항(`"PUS"`) → 422, 저장 안 됨. (Task 1 테스트)
2. Naver 국내선 `fares[]`에 `"discountFare": null`이 섞여 온다 (실측 450건 중 162건) → 파서가 죽지 않고 그 운임은 조건부 후보에서 빠진다. (Task 3 테스트)
3. 인천→제주 Trip(출발 ICN이지만 국내선) → Naver 국내선 API를 쓰고 naver 왕복을 빼야 한다. 출발지가 GMP일 때만 국내선이라고 가정하면 깨진다. (Task 2·3 테스트)
4. Naver 국내선이 403/429·비SSE를 주면 국제선과 같은 `blocked`/`error`로 저장돼 운영 알림에 잡힌다. (Task 3 테스트)
5. 김포→하네다(출발 GMP지만 국제선) → 국제선 API·naver 왕복 유지. (Task 2·3 테스트)

---

### Task 1: 출발지 입력·검증·저장 (config · repo · API)

**Files:**
- Modify: `flight_friend/config.py` (상수 추가)
- Modify: `flight_friend/repo.py:51` (`create_trip`)
- Modify: `flight_friend/api/main.py:50` (`TripCreate`, `create_trip` 핸들러)
- Modify: `flight_friend/api/views.py:299` (`trip_list_item`에 `"origin"`)
- Test: `tests/test_api.py`, `tests/test_repo_trips_runs.py`, `tests/test_schedule.py`

**Interfaces:**
- Produces:
  - `config.DOMESTIC_AIRPORTS: frozenset[str]` (Global Constraints의 15곳)
  - `config.ORIGINS: tuple[str, str] = ("ICN", "GMP")`
  - `config.is_domestic(a: str, b: str) -> bool`
  - `repo.create_trip(destination, out_date, ret_date, prefs, target_price=None, origin: str = "ICN") -> int`
  - API: `POST /api/trips` 본문 `origin`(선택); `GET /api/trips` 항목에 `"origin"`

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/test_api.py`:
```python
def test_create_trip_origin_saved_and_defaults_icn() -> None:
    r = client.post("/api/trips", json=body(destination="CJU", origin="GMP"))
    assert r.status_code == 201
    assert client.get(f"/api/trips/{r.json()['id']}").json()["trip"]["origin"] == "GMP"
    r2 = client.post("/api/trips", json=body())
    assert client.get(f"/api/trips/{r2.json()['id']}").json()["trip"]["origin"] == "ICN"

@pytest.mark.parametrize("origin", ["gmp", " GMP", "PUS", "", "ICNN"])
def test_create_trip_bad_origin_422(origin: str) -> None:
    assert client.post("/api/trips", json=body(origin=origin)).status_code == 422
    assert client.get("/api/trips").json() == []

@pytest.mark.parametrize("dest", ["ICN", "GMP"])
def test_create_trip_destination_origin_airport_422(dest: str) -> None:
    assert client.post("/api/trips", json=body(destination=dest)).status_code == 422
    assert client.post("/api/trips", json=body(destination=dest, origin="GMP")).status_code == 422

def test_list_item_has_origin() -> None:
    client.post("/api/trips", json=body(destination="CJU", origin="GMP"))
    assert client.get("/api/trips").json()[0]["origin"] == "GMP"
```
(`body(**over)`는 키를 그대로 병합하므로 수정 불필요. 기존 `test_trip_list_items`의 `assert set(item) == {...}`에 `"origin"`을 추가한다 — 이 Task가 바꾸는 유일한 기존 단언.)

`tests/test_repo_trips_runs.py`:
```python
def test_create_trip_origin_roundtrip() -> None:
    out, ret = date(2027, 1, 13), date(2027, 1, 16)
    tid = repo.create_trip("CJU", out, ret, Preferences(), origin="GMP")
    assert repo.get_trip(tid).origin == "GMP"
    assert repo.get_trip(repo.create_trip("FUK", out, ret, Preferences())).origin == "ICN"
```

`tests/test_schedule.py`:
```python
def test_is_domestic() -> None:
    assert is_domestic("GMP", "CJU") and is_domestic("ICN", "CJU") and is_domestic("CJU", "GMP")
    assert not is_domestic("GMP", "HND") and not is_domestic("ICN", "FUK")
    assert len(DOMESTIC_AIRPORTS) == 15
```

- [ ] **Step 2: 실패 확인**

Run: `DATABASE_URL=postgresql://flight_user:flight_pass@localhost:5432/flights python -m pytest tests/test_api.py tests/test_repo_trips_runs.py tests/test_schedule.py -q`
Expected: 새 테스트 FAIL (ImportError `is_domestic` / 422 대신 201 / `origin` 키 없음)

- [ ] **Step 3: 구현**

- `config.py`: 상수 3개와 `is_domestic` (두 코드 모두 `DOMESTIC_AIRPORTS`에 있으면 True). `ORIGIN`은 남긴다.
- `repo.create_trip`: `origin` 키워드 인자를 INSERT 컬럼에 추가.
- `TripCreate`: `origin: Literal["ICN", "GMP"] = "ICN"`; `model_validator(mode="after")`로 `destination in ORIGINS`면 `ValueError` (→ 422). 핸들러는 `origin=body.origin`을 넘긴다.
- `trip_list_item` 반환 dict에 `"origin": trip.origin` (`"destination"` 바로 앞).

- [ ] **Step 4: 통과 확인**

Run: 위 Step 2 명령 + 전체 `python -m pytest tests/ -q`
Expected: 전부 PASS (기존 216 + 신규)

- [ ] **Step 5: 커밋**

```bash
git add flight_friend/config.py flight_friend/repo.py flight_friend/api/main.py flight_friend/api/views.py tests/
git commit -m "feat: trip origin (ICN/GMP) on create, domestic airport set"
```

---

### Task 2: 호출 계획 — `planned_calls`, worker 출발지, run 응답 `calls`

**Files:**
- Modify: `flight_friend/domain/schedule.py` (`PlannedCall`, `planned_calls`)
- Modify: `flight_friend/worker.py:58-100` (`_execute`)
- Modify: `flight_friend/api/views.py:340` (`run_view`)
- Test: `tests/test_schedule.py`, `tests/test_worker.py`, `tests/test_api.py`

**Interfaces:**
- Consumes: `config.is_domestic` (Task 1), `repo.create_trip(..., origin=)` (Task 1)
- Produces:
  ```python
  @dataclass(frozen=True)
  class PlannedCall:
      provider: str
      kind: Literal["oneway", "roundtrip"]
      direction: Literal["out", "in"] | None

  def planned_calls(origin: str, destination: str, providers: Sequence[str]) -> list[PlannedCall]
  ```
  순서: 제공자 순서대로 각각 (oneway,out) → (oneway,in) → (roundtrip,None). `is_domestic(origin, destination)`이고 provider가 `"naver"`면 roundtrip 생략.
  - `GET /api/runs/{id}` 응답에 `"calls": [{"provider", "kind", "direction"}]` — 제공자는 `["google_flights", "naver"]` 고정 순서.

- [ ] **Step 1: 실패하는 테스트 작성**

`tests/test_schedule.py`:
```python
def test_planned_calls_international_six() -> None:
    calls = planned_calls("ICN", "FUK", ["google_flights", "naver"])
    assert [(c.provider, c.kind, c.direction) for c in calls] == [
        ("google_flights", "oneway", "out"), ("google_flights", "oneway", "in"), ("google_flights", "roundtrip", None),
        ("naver", "oneway", "out"), ("naver", "oneway", "in"), ("naver", "roundtrip", None),
    ]

@pytest.mark.parametrize("origin", ["GMP", "ICN"])
def test_planned_calls_domestic_drops_naver_roundtrip(origin: str) -> None:
    calls = planned_calls(origin, "CJU", ["google_flights", "naver"])
    assert len(calls) == 5
    assert ("naver", "roundtrip") not in {(c.provider, c.kind) for c in calls}
    assert ("google_flights", "roundtrip") in {(c.provider, c.kind) for c in calls}

def test_planned_calls_gmp_international_keeps_naver_roundtrip() -> None:
    assert len(planned_calls("GMP", "HND", ["google_flights", "naver"])) == 6
```

`tests/test_worker.py` (`make_trip`에 `dest: str = "FUK", origin: str = "ICN"` 키워드를 추가해 `repo.create_trip`에 넘긴다; `fake_spec`의 `dep != "ICN"` 판정은 `dep != trip 출발지`가 아니어도 되므로 그대로 둔다):
```python
def test_domestic_trip_uses_origin_and_skips_naver_roundtrip() -> None:
    trip = make_trip(dest="CJU", origin="GMP")
    run = claim(trip)
    calls: list[tuple[str, str, str, str]] = []
    run_execute(run, trip, [fake_spec("google_flights", calls), fake_spec("naver", calls)])
    assert sorted(c[1:] for c in calls if c[0] == "naver") == sorted(
        [("GMP", "CJU", "2026-12-20"), ("CJU", "GMP", "2026-12-23")]
    )
    assert ("GMP", "CJU", "2026-12-20~2026-12-23") in [c[1:] for c in calls if c[0] == "google_flights"]
    snaps = repo.load_snapshots(trip.id)
    assert len(snaps) == 5
    assert not [s for s in snaps if s.provider == "naver" and s.kind == "roundtrip"]
    assert repo.get_run(run.id).status == "done"
```
기존 `test_execute_run_saves_six_snapshots`는 무변경으로 통과해야 한다.

`tests/test_api.py` (기존 `test_run_detail` 옆):
```python
def test_run_detail_calls_domestic() -> None:
    tid = client.post("/api/trips", json=body(destination="CJU", origin="GMP")).json()["id"]
    run_id = repo.latest_run(tid).id   # 생성 시 큐잉된 manual run
    calls = client.get(f"/api/runs/{run_id}").json()["calls"]
    assert len(calls) == 5
    assert {"provider": "naver", "kind": "roundtrip", "direction": None} not in calls
    assert calls[0] == {"provider": "google_flights", "kind": "oneway", "direction": "out"}
```
기존 `test_run_detail`에 `len(r.json()["calls"]) == 6` 한 줄 추가.

- [ ] **Step 2: 실패 확인**

Run: `DATABASE_URL=... python -m pytest tests/test_schedule.py tests/test_worker.py tests/test_api.py -q`
Expected: 새 테스트 FAIL (ImportError `planned_calls` / naver 왕복 스냅샷 존재 / `calls` 키 없음)

- [ ] **Step 3: 구현**

- `domain/schedule.py`: `PlannedCall`, `planned_calls` (`config.is_domestic` import).
- `worker._execute`: 고정 3칸 루프 대신 `planned_calls(trip.origin, trip.destination, [s.name for s in providers])`를 돌며 plan·factory를 만든다. out → `spec.oneway(trip.origin, trip.destination, trip.out_date)`, in → `spec.oneway(trip.destination, trip.origin, trip.ret_date)`, roundtrip → `spec.roundtrip(trip.origin, trip.destination, trip.out_date, trip.ret_date)`; plan 튜플의 day는 roundtrip이 `trip.out_date`. 시간 초과 기록 루프는 plan 그대로. `worker.py`의 `ORIGIN` import가 안 쓰이게 되면 지운다.
- `views.run_view`: `repo.get_trip(run.trip_id)`로 Trip을 읽어 `"calls"` 추가 (Trip이 없으면 `[]`). 제공자 목록 상수 `PROVIDER_ORDER = ("google_flights", "naver")`를 `views.py`에 둔다.

- [ ] **Step 4: 통과 확인**

Run: `DATABASE_URL=... python -m pytest tests/ -q && python -m ruff check .`
Expected: 전부 PASS, ruff clean

- [ ] **Step 5: 커밋**

```bash
git commit -am "feat: planned provider calls per route; worker uses trip origin"
```

---

### Task 3: Naver 국내선 어댑터

**Files:**
- Create: `tests/fixtures/naver_domestic_gmp_cju.sse`
- Create: `tests/test_naver_domestic.py`
- Modify: `flight_friend/providers/naver.py`

**Interfaces:**
- Consumes: `config.is_domestic` (Task 1), `airlines.flight_key`
- Produces (모두 `naver.py`):
  - `DOMESTIC_API_URL = "https://flight-api.naver.com/flight/domestic/searchFlights"`
  - `build_domestic_search_url(dep: str, arr: str, date_: date) -> str`
  - `_post_search(client, url: str, body: dict, timeout: float)` — 기존 시그니처에 `url` 추가 (기존 호출부 2곳은 `API_URL`)
  - `_domestic_body(dep, arr, date_) -> dict`
  - `_domestic_to_legs(snapshot: dict, dep: str, arr: str, date_: date) -> list[LegQuote]`
  - `search_oneway`는 `is_domestic(dep, arr)`이면 국내선 경로. 시그니처 무변경.

- [ ] **Step 1: fixture 만들기**

2026-12-14 캡처 `/tmp/claude-0/-home-user-my-flight-friend/e0b42b8b-f390-5671-a1c0-8c0d0e2be0d5/scratchpad/dom/gmp_cju_200.txt`(김포→제주 2027-01-13, `limit:200`)의 마지막 `data:` 스냅샷에서, `segment.segmentId` 첫 등장 순서로 앞 6개 항공편의 행만 남겨 `data:{json}\n\n` 한 줄로 저장한다 (`status`는 그대로). 결과: 16행, 항공편 6개 — RS 6347, LJ 6301, KE 5153(코드셰어, opCode LJ), WE 6501, KE 1003, TW 701. 캡처가 없으면 spec §3 본문(`limit:1000`)으로 같은 날짜를 다시 받아 같은 규칙으로 자르고, 아래 기대값을 그 fixture의 실제 값으로 고친다.

- [ ] **Step 2: 실패하는 테스트 작성** (`tests/test_naver_domestic.py`, `pytestmark = pytest.mark.no_db`; `_sse_response`/MockTransport 패턴은 `tests/test_naver.py`와 동일)

```python
_DATE = date(2027, 1, 13)

def test_domestic_parses_and_groups_seat_classes():
    r = _run(fixture_handler, "GMP", "CJU")
    assert r.status == "ok" and r.error is None
    assert [(l.flight_numbers, l.price) for l in r.legs] == [
        (["WE 6501"], 33100), (["RS 6347"], 35300), (["TW 701"], 38000),
        (["LJ 6301"], 40200), (["KE 1003"], 42800),
    ]  # KE 5153(코드셰어) 제외, 가격순

def test_domestic_leg_fields():
    leg = _leg(_run(fixture_handler, "GMP", "CJU"), ["RS 6347"])
    assert leg.flight_key == "2027-01-13|GMP|CJU|06:00|07:15|0|RS"
    assert (leg.airline_iata, leg.airline_name) == ("RS", "에어서울")
    assert (leg.dep_time, leg.arr_time, leg.duration_min, leg.stops) == ("06:00", "07:15", 75, 0)
    url = "https://flight.naver.com/flights/domestic/GMP-CJU-20270113?adult=1&fareType=YC"
    assert leg.booking_url == leg.search_url == build_domestic_search_url("GMP", "CJU", _DATE) == url
    assert (leg.cond_price, leg.cond_label, leg.cond_booking_url) == (33700, "KB국민 체크카드", url)

def test_domestic_cond_only_when_cheaper_and_null_discount_ignored():
    # 모든 운임의 discountFare를 None으로, 한 운임만 가격 이상 할인가로 바꾼 스냅샷
    leg = _leg(_run(handler_from(mutated_snapshot), "GMP", "CJU"), ["RS 6347"])
    assert leg.price == 35300 and leg.cond_price is None and leg.cond_label is None

def test_domestic_drops_airport_mismatch_and_bad_time():
    # RS 6347의 arrival.airportCode="PUS", LJ 6301의 departure.time="6:05"로 바꾼 스냅샷
    nums = [l.flight_numbers for l in _run(handler_from(mutated), "GMP", "CJU").legs]
    assert ["RS 6347"] not in nums and ["LJ 6301"] not in nums and ["WE 6501"] in nums

def test_domestic_empty_flights_is_empty():
    assert _run(handler_from(snapshot_with_flights([])), "GMP", "CJU").status == "empty"

def test_domestic_partner_note_when_incomplete():
    r = _run(handler_from(snapshot_with_status(isComplete=False, completePartnerCount=5)), "GMP", "CJU")
    assert r.status == "ok" and r.error == "partners 5/14"

def test_domestic_request_url_and_body():
    req = captured_request("GMP", "CJU")
    assert str(req.url) == DOMESTIC_API_URL
    body = json.loads(req.content)
    assert body["type"] == "domestic" and body["fareType"] == "YC" and body["tripType"] == "OW"
    assert body["itineraries"] == [{"departureAirport": "GMP", "arrivalAirport": "CJU", "departureDate": "20270113"}]
    assert body["person"] == {"adult": 1, "child": 0, "infant": 0}
    assert body["flightFilter"]["limit"] == 1000 and body["flightFilter"]["filter"] == {"type": "departure"}

@pytest.mark.parametrize("dep,arr,url", [
    ("ICN", "CJU", DOMESTIC_API_URL),   # 인천 출발 국내선
    ("GMP", "HND", API_URL),            # 김포 출발 국제선
    ("ICN", "FUK", API_URL),
])
def test_branch_by_route(dep, arr, url):
    assert str(captured_request(dep, arr).url) == url

@pytest.mark.parametrize("code,status", [(403, "blocked"), (429, "blocked"), (500, "error")])
def test_domestic_http_status(code, status):
    assert _run(lambda req: httpx.Response(code), "GMP", "CJU").status == status
```
헬퍼(`fixture_handler`, `handler_from`, `snapshot_with_*`, `captured_request`)는 fixture JSON을 `copy.deepcopy`해 바꾸는 작은 함수로 이 파일 안에 둔다.

- [ ] **Step 3: 실패 확인**

Run: `python -m pytest tests/test_naver_domestic.py -q`
Expected: FAIL (ImportError `DOMESTIC_API_URL`)

- [ ] **Step 4: 구현** (`naver.py`; 규칙은 spec §4.3 1–7)

- `_post_search`에 `url` 인자 추가, 호출부 갱신.
- 미완료 메모: 국내선은 `status.isComplete`/`completePartnerCount`/`availablePartnerCount` → `"partners {complete}/{available}"`. 기존 `_partner_note`(국제선 키)는 그대로 두고 국내선용 작은 함수를 따로 둔다.
- `_domestic_to_legs`: 행이 dict가 아니거나 필수 키가 없으면 그 행만 건너뛴다 (국제선 `test_malformed_*`와 같은 태도). `discountFare`가 None·누락이면 조건부 후보 아님.
- 국내선 경로에서 `search_url`·`booking_url`·`cond_booking_url`은 모두 `build_domestic_search_url`.

- [ ] **Step 5: 통과 확인**

Run: `python -m pytest tests/test_naver_domestic.py tests/test_naver.py -q && python -m ruff check .`
Expected: 전부 PASS (기존 Naver 테스트 무변경 통과), ruff clean

- [ ] **Step 6: 실측 1회 (네트워크)**

Run: 스크래치 스크립트로 `naver.search_oneway(httpx.AsyncClient(), "GMP", "CJU", 오늘+30일)`과 `("ICN","CJU")`, `("GMP","HND")` 호출.
Expected: 셋 다 `ok`; GMP→CJU 항공편 수가 80편 안팎(국내선 전체가 잘리지 않음).

- [ ] **Step 7: 커밋**

```bash
git add tests/fixtures/naver_domestic_gmp_cju.sse tests/test_naver_domestic.py flight_friend/providers/naver.py
git commit -m "feat: Naver domestic search for Korean domestic routes"
```

---

### Task 4: 화면 — 출발 토글, 김포 출발 표시, 진행 칩

**Files:**
- Modify: `flight_front/web/src/types.ts` (`TripCreateInput.origin?: "ICN" | "GMP"`, 목록 항목 `origin: string`, run 응답 `calls: PlannedCall[]`)
- Modify: `flight_front/web/src/pages/NewTrip.tsx`
- Modify: `flight_front/web/src/components/inputs/DestinationCombobox.tsx` (prop `exclude?: string[]`)
- Modify: `flight_front/web/src/components/dashboard/DashboardTripCard.tsx:81`, `components/trip/TripHeader.tsx:48`, `components/trip/TripSettingsSheet.tsx:156`
- Modify: `flight_front/web/src/components/trip/RunProgress.tsx`, `pages/TripPage.tsx:211-227`
- Create(필요 시): `flight_front/web/src/components/common/OriginNote.tsx`

**Interfaces:**
- Consumes: API `origin`(Task 1), run `calls`(Task 2)
- Produces:
  - `export interface PlannedCall { provider: string; kind: "oneway" | "roundtrip"; direction: "out" | "in" | null }`
  - `OriginNote({ origin }: { origin: string })` — `origin === "GMP"`이면 `<span className="text-xs text-muted-foreground">김포 출발</span>`, 아니면 `null`. 세 화면에서 같은 컴포넌트를 쓴다.
  - `RunProgress({ snapshots, calls }: { snapshots: RunSnapshotStatus[]; calls: PlannedCall[] })`

- [ ] **Step 1: 구현**

- NewTrip: "목적지" 섹션 위에 "출발" 섹션 — 버튼 두 개(인천 / 김포, `aria-pressed`), 기본 `"ICN"`, `createTrip({ origin, destination, ... })`. 목적지 콤보박스에 `exclude={["ICN", "GMP"]}`.
- DestinationCombobox: `exclude`에 든 코드는 검색 결과·인기 목록에서 뺀다.
- 세 화면: 목적지 이름 뒤에 `<OriginNote origin={trip.origin} />`.
- RunProgress: `calls`를 순서대로 칩으로 그린다. 라벨은 기존 매핑(out→가는편, in→오는편, roundtrip→왕복), 상태 판정은 기존 로직 그대로. TripPage는 `calls={run?.calls ?? []}`를 넘기고, 더 쓰이지 않는 `providerIds` 계산은 지운다 (다른 곳에서 쓰면 유지).

- [ ] **Step 2: 빌드 확인**

Run: `cd flight_front/web && npm run build`
Expected: tsc 오류 없음, vite build 성공

- [ ] **Step 3: 커밋**

```bash
git commit -am "feat(web): origin toggle, Gimpo label, progress chips from planned calls"
```

---

### Task 5: 시드·화면 확인·실측 run·문서

**Files:**
- Modify: `scripts/dev_seed.py` (김포→제주 Trip `seed_e`)
- Modify: `AGENTS.md` (§ 데이터 소스 줄: Naver 국내선 분기; config 상수 목록에 `DOMESTIC_AIRPORTS`, `ORIGINS`)
- Modify: `README.md` (주요 기능에 "인천·김포 출발 선택, 제주 등 국내선(Naver 국내선 API)")
- Modify: `docs/log.md` (작업 로그 1항목)

- [ ] **Step 1: 시드 추가** — `seed_e()`: `repo.create_trip("CJU", 오늘+30일, 오늘+33일, Preferences(), origin="GMP")`에 GF·Naver 편도 스냅샷(같은 항공편 2개 이상 겹치게) + GF 왕복 1건, run `done`. `main()`에서 호출.

- [ ] **Step 2: 화면 확인**

Run: `python scripts/dev_seed.py --reset` → `uvicorn flight_friend.api.main:app` (빌드된 SPA) → `python scripts/ui_snap.py --base http://localhost:8000 --out <scratchpad>/shots / /new /trips/<seed_e id>` (+ `--dark` 한 번)
Expected: 종료 코드 0 (390px 가로 넘침 없음). 스크린샷에서 확인: 새 Trip 화면 출발 토글(인천 선택), 대시보드·상세 헤더에 "김포 출발", 인천 Trip에는 문구 없음, 목적지 검색에 "인천"·"김포" 미노출.

- [ ] **Step 3: 실측 run (로컬 worker, 네트워크)**

Run: 로컬 DB에 김포→제주 Trip을 API로 만들고 `python -u -m flight_friend.worker`를 run 1회가 끝날 때까지 실행 (crawl4ai 브라우저가 안 뜨면 `PLAYWRIGHT_BROWSERS_PATH`를 사전 설치 Chromium으로 연결).
Expected: run `done`, 스냅샷 5건 모두 `ok`(GF 3, Naver 2), `GET /api/trips/{id}`의 가는 편 카드 중 GF·Naver 가격이 함께 붙은 항공편이 1개 이상.

- [ ] **Step 4: 문서 갱신·전체 확인**

Run: `DATABASE_URL=... python -m pytest tests/ -q && python -m ruff check . && (cd flight_front/web && npm run build)`
Expected: 전부 통과. `docs/log.md`에 테스트 수·실측 결과를 기록.

- [ ] **Step 5: 커밋**

```bash
git add scripts/dev_seed.py AGENTS.md README.md docs/log.md
git commit -m "docs: domestic routes; seed Gimpo-Jeju trip"
```
