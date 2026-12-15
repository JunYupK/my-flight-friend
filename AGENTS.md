# AGENTS.md — flight-friend

> Claude Code가 이 레포에서 작업할 때 항상 먼저 읽는 하네스(Harness) 명세서.
> 규칙은 테스트와 린터로 기계적으로 강제하는 것을 목표로 한다 — 충돌 시 본 문서 우선.
> 설계 원문: `docs/superpowers/specs/2026-09-28-flight-friend-v2-design.md`

---

## 1. 프로젝트 개요 (V2)

**ICN 출발 해외 항공권 추적 서비스.** 사용자가 **Trip**(목적지·출발일·귀국일·선호)을 만들면 그 Trip을 중심으로
가격을 추적한다.

- **Trip 중심:** 모든 화면/알림/조회의 단위는 Trip. 전역 "딜 목록"은 없다.
- **스냅샷 관측:** 한 번의 재확인 = 한 `search_run`, 제공자별 결과 = `snapshot`. 관측값은 append-only로 쌓고 덮어쓰지 않는다.
- **사용자 트리거 재확인:** 웹에서 사용자가 "다시 확인"을 누르면 run이 큐잉되고, 상주 worker가 처리한다 (수동 쿨다운 있음).
  추적 중(`tracking`) Trip은 worker가 출발까지 남은 일수 티어에 따라 자동 갱신한다.
- 데이터 소스는 Google Flights(크롤링, 편도 leg + 왕복 rt)와 Naver(내부 API `searchFlights` 직접 호출, SSE, 쿠키 불필요, 데스크톱 UA)다.
  Naver는 카드 조건부 요금을 `cond_*`로 함께 보관한다. 제공자는 어댑터 인터페이스로 추가한다 (§5).
- 출발 공항은 Trip마다 인천·김포 중 하나(`trips.origin`, 생성 후 변경 불가). 국내선(두 공항 모두 `DOMESTIC_AIRPORTS`)이면
  Naver는 국내선 API(`flight/domestic/searchFlights`)로 분기하고 왕복 호출은 하지 않는다.
  어떤 호출을 할지는 `domain/schedule.planned_calls`가 정하고, worker와 run 응답(`calls`, 진행 칩)이 같이 쓴다.

**배포:** OCI 한국 리전 단일 `docker-compose.yml`. `app`(FastAPI + SPA), `worker`(상주, Chromium), `db`, `caddy`.

> **V1은 제거됨 (Task 17).** 코드는 커밋 `d8e0422`(V2 직전 master)에 있다 (`git show d8e0422:<경로>`). V1 테이블은 `scripts/v1_freeze.sql`로 `v1` 스키마에 동결.

---

## 2. 아키텍처 레이어 (의존성 방향 엄수)

```
types/config → db/repo → providers → domain → worker / api views → api main → web
```

| 레이어 | 위치 | 책임 | 금지 |
|--------|------|------|------|
| **Types/Config** | `flight_friend/types.py`, `config.py` | 데이터클래스, 잠정 상수 | 로직, I/O |
| **DB/Repo** | `flight_friend/db.py`, `repo.py` | 스키마(`init_schema()`), CRUD, 트랜잭션 | 비즈니스 로직, HTTP 의존 |
| **Providers** | `flight_friend/providers/` (`google_flights.py`, `naver.py`) | 외부 수집(크롤링·API), 결과를 `ProviderResult`로 정규화 | DB 접근, 웹 프레임워크 |
| **Domain** | `flight_friend/domain/` (`results`, `schedule`, `tracking`) | 순수 로직: 결과 조합·후보·near-miss, 갱신 주기, 알림 판정 | `fastapi`/`starlette`, `db`/`repo` import |
| **Worker** | `flight_friend/worker.py`, `notifier.py` | run 소비, provider 호출, snapshot 저장, 알림 판정·발송 | 웹 프레임워크 |
| **History** | `flight_friend/history.py` | 이력 읽기(worker·views 공용): 수집별 요약 캐시(`run_summaries`), 현재 상태용 스냅샷(최신 것에만 견적) | 웹 프레임워크 |
| **Views** | `flight_friend/api/views.py` | repo + domain → JSON 직렬화 dict | `fastapi`/`starlette` import |
| **API** | `flight_friend/api/main.py` | HTTP 엔드포인트(`/api/*`, `/healthz`), SPA 서빙 | `providers` import, SQL 직접 작성 |
| **Web** | `flight_front/web/src/` | React SPA (Vite·Tailwind v4·shadcn/ui, 경로 별칭 `@/` → `src/`). 컴포넌트는 `components/{ui,common,layout,dashboard,inputs,trip}`, 모든 호출은 `api.ts` 경유 | 백엔드 모듈 import, 컴포넌트에서 `fetch()` 직접 호출 |

`tests/test_architecture.py`가 위 금지 규칙(views/domain/providers/db/repo → 웹 프레임워크, api/main → providers, domain → db/repo)을
`ast` 정적 분석으로 검증한다 (DB 불필요, CI 항상 실행).

---

## 3. 파일 위치 규칙

표에 없는 경우 가장 가까운 레이어에 두고, 그 선택을 작업 보고에 적는다.

| 무엇을 만드는가 | 위치 |
|----------------|------|
| DB 쿼리 함수 / 스키마 변경 | `flight_friend/repo.py` / `db.py` |
| 순수 로직 (조합·주기·알림 판정) | `flight_friend/domain/` |
| 새 데이터 소스 | `flight_friend/providers/{source}.py` |
| JSON 응답 조립 | `flight_friend/api/views.py` |
| HTTP 엔드포인트 | `flight_friend/api/main.py` |
| 잠정 상수 | `flight_friend/config.py`, `domain/schedule.py` |
| 페이지 | `flight_front/web/src/pages/` |
| shadcn/ui 기본 컴포넌트 (CLI로 추가) | `flight_front/web/src/components/ui/` |
| 여러 화면 공용 (배지·가격·빈/오류 상태) | `flight_front/web/src/components/common/` |
| 화면별 컴포넌트 | `flight_front/web/src/components/{layout,dashboard,inputs,trip}/` |
| 제공자 이름·색·상태 문구 | `flight_front/web/src/lib/providers.ts` |
| 공항 검색 목록 (생성물, 직접 수정 금지) | `flight_front/web/src/data/airports.json` ← `scripts/gen_airports.py`, 인기 목록·검색은 `data/airports.ts` |
| 테마 토큰 (라이트·다크) | `flight_front/web/src/index.css` (`:root` / `.dark`) |
| API 클라이언트 / 공유 타입 | `flight_front/web/src/api.ts` / `types.ts` |
| 테스트 | `tests/test_<모듈>.py` (fixture 파일은 `tests/fixtures/`) |
| 아키텍처 규칙 | `tests/test_architecture.py` |
| 작업 로그 (task마다 항목 추가) | `docs/log.md` |
| 보류·후속 항목 / 알려진 이슈 | `docs/TODOS.md` / `docs/ISSUES.md` |
| 설계(spec) / 구현 계획(plan) | `docs/superpowers/specs/` / `docs/superpowers/plans/` |

---

## 4. 코딩 규칙

- **Python:** 타입 힌트 필수(파라미터·반환), `Any` 지양. 하드코딩 금지 — URL/크리덴셜/DB 연결은 환경변수 경유.
  provider는 개별 실패를 예외로 던지지 말고 `ProviderResult(status="error", ...)`로 흡수한다.
- **TypeScript/React:** `as` 단언·`any` 금지(`unknown` + type guard), 컴포넌트에서 직접 `fetch` 금지(`api.ts` 경유),
  전역 상태 라이브러리 금지(`useState`/`useEffect`).

---

## 5. Provider 어댑터 인터페이스

provider 모듈은 크롤러(`Crawler` Protocol)를 주입받는 async 함수로 노출하고 항상 `ProviderResult`를 돌려준다.
(현재: `providers/google_flights.py` — `search_oneway(crawler, dep, arr, date)`, `search_roundtrip(...)`; `providers/naver.py`는 HTTP 직접 호출이라 crawler 없이 같은 형태)

```python
@dataclass
class ProviderResult:
    status: Literal["ok", "empty", "blocked", "error"]
    legs: list[LegQuote]   # 편도 견적
    rts: list[RtQuote]     # 왕복 견적
    error: str | None
    seconds: float
```

- `blocked`(차단 의심)와 `empty`(결과 없음)를 구분한다. 예외는 `error`로 흡수.
- worker는 provider 함수를 주입 가능한 인자로 받는다 → 테스트에서 실제 크롤링 없이 fake로 대체.
- 신규 provider는 `providers/`에 추가하고 worker의 provider 목록에만 등록한다 (api/main은 모른다).

---

## 6. DB 규칙 (V2 테이블)

| 테이블 | 역할 | 성격 |
|--------|------|------|
| `trips` | 사용자 Trip(목적지·날짜·선호·tracking·archived_at) | 갱신(UPDATE) |
| `search_runs` | 재확인 요청/진행 상태(queued→running→done/error) | 갱신 |
| `snapshots` | run × provider × kind(oneway/roundtrip) 관측 1건 + status/error | **append-only** |
| `leg_quotes` | snapshot에 딸린 편도 견적 | **append-only** |
| `rt_quotes` | snapshot에 딸린 왕복 견적 | **append-only** |
| `alerts` | 알림 발송 이력(dedup/쿨다운 기준) | 갱신/기록 |
| `run_summaries` | 끝난 run의 조건 내 최저값 캐시(`RunValue`), snapshots에서 파생 — prefs·스냅샷 수가 바뀌면 `history`가 다시 계산 | 캐시(upsert) |

- `snapshots`/`leg_quotes`/`rt_quotes`는 UPDATE·DELETE 금지 (이력 = 가격 추이의 원천).
- 스키마 진입점은 `flight_friend/db.py`의 `init_schema()` (V1의 `init_db()` 아님). **API 기동(lifespan)과 worker 시작(`main_loop` 최상단)이 호출**하며, advisory lock으로 동시 실행에 안전하다. 변경은 `IF NOT EXISTS` / `ADD COLUMN IF NOT EXISTS`로 추가, 멱등 필수.
- `/healthz`는 `db.schema_ready()`로 스키마·DB 연결을 확인해 실패 시 503을 돌려준다.
- 모든 DB 접근은 `repo.py` 경유. `db.get_conn()`은 프로세스 단위 커넥션 풀(최대 10, 고갈 시 대기, 시간대 Asia/Seoul)에서 빌려 쓴다. 이력 전체(`load_snapshots`)를 화면·알림 경로에서 읽지 않는다 — 추이·통계는 `history.run_values_for(_trips)`, 현재 상태는 `history.current_snapshots`(여러 Trip은 묶어서, `latest_runs`도 동일). 테스트는 `tests/conftest.py`의 `clean_db` fixture로 격리.
- **V1 테이블(`raw_legs`, `flight_legs`, `deals`, `price_events`, `price_history`, `alert_state`, `collection_runs` 등)은 동결.**
  `scripts/v1_freeze.sql`이 `v1` 스키마로 옮긴다 (분석용 읽기만). V2는 읽지도 쓰지도 않는다.

---

## 7. 잠정 상수

실측 전 잠정치이며 코드 상수 한 곳에서만 바꾼다.

- `flight_friend/config.py`: `ORIGIN`(기본 출발지), `ORIGINS`(ICN·GMP), `DOMESTIC_AIRPORTS`(국내 15곳), `MANUAL_COOLDOWN`(5분), `STUCK_RUN_AFTER`(10분), `NEAR_MISS_MIN_PCT/KRW`,
  `ALERT_DROP_PCT/KRW`, `MIN_TRACKING_DAYS`
- `flight_friend/domain/schedule.py`: 갱신 주기 티어 `FAR/NEAR_TIER_DAYS`, `FAR/MID/NEAR_INTERVAL` (출발까지 남은 일수 기준)

---

## 8. 테스트 규칙

- 테스트는 `tests/` 한 곳. `conftest.py`의 autouse `clean_db`가 매 테스트 스키마 보장 + TRUNCATE 하므로 PostgreSQL 필요(`DATABASE_URL`).
  DB가 필요 없는 정적 분석 모듈은 `pytestmark = pytest.mark.no_db`로 빠진다 (`tests/test_architecture.py`).
- 새 `repo.py` 함수 → 테스트 동반. 외부 호출(크롤링/알림)은 fake·mock 필수.
- 실행:

```bash
DATABASE_URL=postgresql://flight_user:flight_pass@localhost:5432/flights pytest tests/ -q
ruff check .            # CI는 ruff==0.16.9 고정
```

---

## 9. 운영 · 배포

- `docker compose up -d` → db (로컬 개발)
- `docker compose --profile full up -d` → app / worker / caddy 포함 풀 스택
- `worker`는 `Dockerfile.collector`(crawl4ai + Chromium)로 빌드, `restart: unless-stopped` 상주. 크롤러가 무거워 배포 시
  app 헬스체크 이후 별도 빌드·기동한다 (`.github/workflows/deploy.yml`).
- `app` 헬스체크와 배포 readiness probe는 `/healthz` (`{"ok": true}`).
- CI(`ci.yml`): `pytest tests/` + `ruff check .` + React build. 실패 시 배포(`deploy.yml`) 미트리거. master push + CI 성공 → SSH 자동 배포.
- 알림 채널은 Telegram 1순위 → Discord 2순위 fallback, 첫 성공 채널만 발송 (`flight_friend/notifier.py`).
- 운영 알림(수집 실패·차단)은 제공자별로 `alerts.kind = ops:{provider}`, 제공자마다 6시간 쿨다운.

### 환경 변수

```bash
DATABASE_URL=postgresql://flight_user:flight_pass@localhost:5432/flights   # 필수
TELEGRAM_BOT_TOKEN= / TELEGRAM_CHAT_ID=     # 선택 — 알림 1순위
DISCORD_WEBHOOK_URL=                        # 선택 — 알림 2순위
DB_PASSWORD=flight_pass / DOMAIN=localhost  # docker-compose
PUBLIC_BASE_URL=                            # 선택 — 알림의 Trip 링크 기준 URL
```

신규 환경변수는 `docker-compose.yml` + `.env.example` + 본 섹션을 같이 갱신한다.

---

## 10. 금지사항

레이어 import 규칙(web 프레임워크·providers·db/repo import)은 `tests/test_architecture.py`가 검사한다. 그 밖에 테스트로 잡히지 않는 것:

```
❌ V1 테이블(v1 스키마) 쓰기 — 동결된 분석용 데이터
❌ api/main.py 에 SQL 직접 작성 (repo.py 경유)
❌ React 컴포넌트에서 직접 fetch() 호출 (api.ts 경유)
❌ snapshots / leg_quotes / rt_quotes 의 UPDATE·DELETE (append-only, 행 삭제는 Trip 삭제 CASCADE만)
❌ 하드코딩된 DATABASE_URL·크리덴셜
❌ 테스트에서 실제 외부 API 호출 (크롤러/알림 mock 필수)
❌ 크롤러 코드에서 asyncio.run() 중첩
❌ notifier 에 비즈니스 로직(메시지 포맷 외) 추가
```

---

## 11. 완료 기준 (Definition of Done)

작업은 아래를 모두 만족해야 끝이다. 구현 → 실행 → 실패 수정까지가 한 작업이다.

1. `DATABASE_URL=... python -m pytest tests/ -q`, `python -m ruff check .`, `cd flight_front/web && npm run build` 통과.
2. 화면을 바꿨으면 `scripts/dev_seed.py` + `scripts/ui_snap.py`로 1200/390px 스크린샷을 찍어 직접 확인하고, 390px 가로 넘침이 없다.
3. API를 바꿨으면 키·엔드포인트 추가만 하고(기존 의미 불변) `types.ts`를 함께 갱신, 스키마를 바꿨으면 `init_schema()` 멱등.
4. `docs/log.md`에 항목 추가(한 일·검증·결정, 화면 작업은 브라우저로 본 것과 코드로만 본 것 구분), 작업 브랜치에 커밋·푸시.

---

## 12. 명령어 레퍼런스

```bash
docker compose up -d                                   # DB
docker compose --profile full up -d                    # 풀 스택 (배포 서버)

python -u -m flight_friend.worker                      # worker (crawl4ai + Chromium 필요)
uvicorn flight_friend.api.main:app --reload            # API (/api/*, /healthz, SPA)

DATABASE_URL=postgresql://flight_user:flight_pass@localhost:5432/flights pytest tests/ -q
cd flight_front/web && npm run dev                     # 프론트 개발 서버
cd flight_front/web && npm run build                   # 프론트 빌드 (API가 dist 서빙)

python scripts/gen_airports.py                         # 공항 검색 목록 재생성 (OurAirports + Naver 한국어 이름, 네트워크 필요)
python scripts/dev_seed.py --reset                     # 화면 확인용 시드 Trip 4종 (localhost DB만, a= b= c= d= 출력)
python scripts/ui_snap.py --out <dir> [--dark] [--chromium PATH] / /trips/1 /admin
                                                       # 1200/390px 전체 스크린샷, 390px 가로 스크롤이면 OVERFLOW·종료 1
```
