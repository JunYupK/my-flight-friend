# 작업 로그 (Work Log)

> 작업 단위 기록. 이전 결정·맥락이 필요할 때 "현재 상태"와 관련 최신 항목만 참고하면 된다(전부 읽을 필요 없음).
> **작업이 끝나면 항목을 추가한다.** 최신 항목이 맨 아래.
>
> 항목 형식:
> ```
> ## YYYY-MM-DD — <작업자: Claude Code | Codex> — <task 제목>
> - 브랜치 / 커밋:
> - 한 일:
> - 검증: (실행한 명령과 결과)
> - 결정 / 발견:
> - 다음 작업자에게: (남은 일, 주의점)
> ```

## 현재 상태

_갱신: 2026-12-15_

- **운영 중 (V2):** Trip 중심 추적, 제공자 Google Flights + Naver, OCI 단일 서버 배포. 설계 `docs/superpowers/specs/2026-09-28-flight-friend-v2-design.md`.
- **완료:** M1(PR #62), V1 은퇴(#63, V1 코드는 커밋 `d8e0422`), M2 Naver(#64), FE 대개편(#65), Trip 삭제(#66), 문서 정리·README(#67), 전 세계 공항 검색(#68), 수집별 가격 추이(#69), 커넥션 풀·대시보드 쿼리(#71), 요약 캐시·압축(#72). 국내선(김포 출발·Naver 국내선) 브랜치 작업 완료 — PR 대기.
- **보류:** Skyscanner(PerimeterX 차단, 근거·재개 조건은 `TODOS.md`).
- **사용자 서버 작업 대기:** `pg_dump` 백업 → `scripts/v1_freeze.sql` (로컬 리허설 통과).
- **다음 후보:** V1 데이터 활용(서버에서 V1 규모 쿼리 결과 대기).
- 작업 브랜치: `claude/dazzling-shannon-4x04v7`. 문서는 `docs/`, README는 루트.

## 2026-09-28 — Claude Code — superpowers 스킬 벤더링 + SessionStart 훅 수정

- 브랜치 / 커밋: PR #60, #61 (머지 완료), `cbe63d1`
- 한 일:
  - obra/superpowers v6.4.2 스킬 14종을 `.claude/skills/`에 벤더링 (플러그인 방식은 클라우드 세션에서 로드 안 됨).
  - SessionStart 훅 설정을 표준 형식(`hooks` 배열 중첩)으로 수정.
  - 훅이 MCP API 키를 추적 파일 `.claude/settings.json`에 쓰던 문제 → gitignore된 `.claude/settings.local.json`에 쓰도록 변경.
- 검증: 세션 스킬 목록에 14종 로드 확인, 훅 실행 시 `settings.local.json` 생성 + `git check-ignore` 확인.
- 다음 작업자에게: `flight-friend` MCP가 `mcpServers` 키로 실제 연결되는지는 미확인 (공식 위치는 `.mcp.json`).

## 2026-09-28 — Claude Code — V2 브레인스토밍 + spike + 설계 문서

- 브랜치 / 커밋: `410358f` (설계 문서)
- 한 일:
  - V1 코드 전수 조사 → V1 가격 신뢰성 문제의 코드 원인 규명 (`flight_legs` `LEAST` UPSERT, `deals.last_checked_at`=재계산 시각, 날짜별 하루 1회 이하 갱신, Top-5 저장).
  - superpowers brainstorming으로 V2 제품·UX·기술 결정 합의 (설계 문서 §2–§11).
  - Spike 스크립트(`spike_trip_search.py`, throwaway, 레포 미포함)로 OCI에서 실측: 템플릿 없는 GF `tfs` 생성 확인, GF 페이지 8–10초, Naver 0건(불능), GF 왕복 vs 편도 합 비교, V1 표시가 왜곡(+11%, p90 +33.7%).
  - 설계 문서 작성.
- 검증: OCI 실측 수치는 설계 문서 §13 부록.
- 결정 / 발견: 결정 목록은 설계 문서가 원본. 특히 Naver 수집기는 2026-08-31 이후 동작하지 않음 → M1은 GF만, Naver는 병행 spike 후 M2.
- 다음 작업자에게:
  - **V1 수집기(`scripts/collect_and_diagnose.sh`, `main.py`)를 돌리지 말 것** — `cleanup_old_data()`가 `raw_legs`를 삭제한다.
  - OCI에서 spike cron(30분 주기)이 돌고 있음. 결과는 사용자가 전달 예정.

## 2026-09-28 — Claude Code — 작업 로그 도입 + M1 구현 계획

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (이 항목이 포함된 커밋)
- 한 일:
  - `log.md` 도입 (Claude Code / Codex 교대 작업용 공용 로그).
  - superpowers writing-plans로 M1 구현 계획 작성: `docs/superpowers/plans/2026-09-28-flight-friend-v2-m1.md` — 17 tasks (백엔드 1–11, 프론트 12–15, 배포 16, V1 은퇴 17[사용자 게이트]).
- 검증: 계획 자체 검토(스펙 커버리지, 타입·시그니처 일관성, Review Focus 테스트 배치). 코드 변경 없음.
- 결정 / 발견: V2 코드는 새 패키지 `flight_friend/`에 작성, V1은 Task 17 전까지 그대로 둔다. 잠정 상수는 `flight_friend/config.py` 한 곳.
- 다음 작업자에게: 사용자 계획 승인 + 실행 방식 선택 후 Task 1 시작. 각 task는 Interfaces 블록만 보고 독립 수행 가능하도록 작성됨.

## 2026-09-28 — Claude Code — Task 1: V2 패키지 골격 · 타입 · 스키마

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (이 항목이 포함된 커밋)
- 한 일:
  - `flight_friend/` 패키지 신설: `config.py`(잠정 상수), `types.py`(`Preferences`/`Trip`/`Run`/`LegQuote`/`RtQuote`/`ProviderResult`/`Snapshot` 데이터클래스), `db.py`(`get_conn()` — `flight_monitor.storage.get_conn`과 동일 패턴, `init_schema()` — 스펙 §9.3의 6개 테이블을 `CREATE TABLE IF NOT EXISTS`로 멱등 생성).
  - `tests/v2/` 신설: `conftest.py`(autouse `v2_db` 픽스처 — `init_schema()` 후 yield, 종료 시 6개 테이블 TRUNCATE), `test_db.py`(스키마 멱등성 + FK CASCADE 검증).
  - 컨트롤러 재정 사항 반영: `alerts.trip_id` nullable(ops 알림), `snapshots.direction` nullable(왕복 스냅샷), `trips.origin`/`adults`/`cabin` 기본값, `Preferences` 리스트 필드는 `field(default_factory=list)`, `Preferences.from_dict`는 JSON 라운드트립(튜플→리스트) 및 빈 dict를 모두 수용.
- 검증:
  - RED: `DATABASE_URL=... pytest tests/v2/test_db.py -v` → `ModuleNotFoundError: No module named 'flight_friend'` (conftest 임포트 단계에서 실패).
  - GREEN: `DATABASE_URL=... pytest tests/v2 -v` → `2 passed`.
  - 전체 스위트: `DATABASE_URL=... pytest tests/ -v` → `91 passed`(V1 베이스라인 89 + V2 신규 2, V1 무변경 확인).
  - `ruff check flight_friend tests/v2` → clean (1건 `UP035` typing.Generator→collections.abc.Generator 수정 후 통과).
  - `Preferences.to_dict()`→`json.dumps`→`json.loads`→`from_dict()` 라운드트립 및 `from_dict({})` 별도 스크립트로 수동 검증 (동일성 확인).
- 결정 / 발견:
  - 기존 V1 테스트들처럼 `tests/v2/` 아래 파일에서도 `sys.path.insert(0, ...)`로 프로젝트 루트를 직접 추가해야 임포트가 됨 (레포에 패키지 설치/`pyproject.toml` 없음, top-level `conftest.py`도 없음). `tests/v2/conftest.py`와 `tests/v2/test_db.py` 양쪽에 추가.
  - 인덱스 4개(`search_runs(status, requested_at)`, `snapshots(trip_id, observed_at)`, `leg_quotes(snapshot_id)`, `rt_quotes(snapshot_id)`)와 `alerts(trip_id, kind, sent_at)` 모두 브리프 지시대로 생성. 모든 FK `ON DELETE CASCADE`.
- 다음 작업자에게: Task 2로 진행. `snapshots`/`leg_quotes`/`rt_quotes`는 append-only이므로 UPDATE 로직을 넣지 말 것(스펙 §9.3). 단 `trips`(prefs/tracking/target_price 수정)와 `search_runs`(status 전이)는 이후 task에서 정상적으로 UPDATE 대상이다.

## 2026-09-28 — Claude Code — Task 2: Repository — trips · runs

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (이 항목이 포함된 커밋)
- 한 일:
  - `flight_friend/repo.py` 신설: `create_trip`/`get_trip`/`list_trips`/`update_trip`(prefs·tracking·target_price 부분 수정, `clear_target`으로 NULL 지정), `enqueue_run`/`get_run`/`latest_run`, `claim_next_run`(`FOR UPDATE SKIP LOCKED`로 가장 오래된 `queued` 1건을 `running`+`started_at=now()`로 전이 후 반환), `finish_run`, `expire_stuck_runs`(`running` && `started_at < now()-older_than` → `error`), `has_open_run`(`queued`/`running` 존재 여부).
  - `RealDictCursor` → dataclass 변환 헬퍼 2개(`_row_to_trip`, `_row_to_run`)로 공통화.
  - `tests/v2/test_repo_trips_runs.py` 신설 (14 케이스): prefs 왕복(`out_dep_window` 튜플 복원 포함), `list_trips` 출국일 정렬, `update_trip` 부분 수정(prefs만 바꿔도 tracking 유지) + target_price 수정/해제, run 생성·조회·`latest_run`, `claim_next_run` FIFO·단일 처리·큐 소진 시 `None`, `finish_run`, `expire_stuck_runs`(11분 전으로 강제 UPDATE 후 만료 확인 + 최근 건은 미만료), `has_open_run` 상태 전이별 확인.
- 검증:
  - RED: `DATABASE_URL=... pytest tests/v2/test_repo_trips_runs.py -v` → `ImportError: cannot import name 'repo' from 'flight_friend'` (collection error).
  - GREEN: `DATABASE_URL=... pytest tests/v2/test_repo_trips_runs.py -v` → `14 passed`.
  - `DATABASE_URL=... pytest tests/v2 -v` → `18 passed`.
  - 전체 스위트: `DATABASE_URL=... pytest tests/ -v` → `107 passed`(기존 93 + 신규 14, V1 무변경 확인).
  - `ruff check flight_friend tests/v2` → clean.
- 결정 / 발견:
  - `create_trip`은 브리프 시그니처대로 `destination`/`out_date`/`ret_date`/`prefs`/`target_price`만 받고, `origin`/`adults`/`cabin`은 스키마 기본값(`'ICN'`/`1`/`'economy'`)에 위임.
  - `update_trip`의 SET절은 전달된 인자만 동적으로 조립(빈 경우 UPDATE 미실행) — `prefs`만 넘겨도 `tracking` 등 다른 컬럼은 그대로 유지됨을 테스트로 확인.
  - `expire_stuck_runs`는 만료 시 `finished_at=now()`도 함께 기록(`finish_run`과 동일한 종료 시맨틱 유지) — 브리프에 명시되진 않았으나 "종료된 run은 finished_at을 가진다"는 기존 일관성에 맞춤.
- 다음 작업자에게: Task 3으로 진행. `search_runs.status`는 `'queued'→'running'→'done'|'error'` 전이만 이 레포 함수들로 이루어지므로, 이후 task에서 직접 SQL로 status를 건드리지 말 것.

## 2026-09-28 — Claude Code — Task 3: Repository — snapshots · quotes · alerts · admin

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (이 항목이 포함된 커밋)
- 한 일:
  - `flight_friend/repo.py`에 추가: `save_snapshot`(snapshot 1행 INSERT 후 `execute_values`로 `leg_quotes`/`rt_quotes` 일괄 INSERT, `card_count = len(result.legs) + len(result.rts)`, 한 커넥션/트랜잭션), `load_snapshots`(trip_id 기준, `since` 옵션 필터, `observed_at` 오름차순, 각 snapshot에 legs/rts 채워 반환), `record_alert`/`last_alert`(컨트롤러 재정에 따라 `trip_id: int | None` — `None`은 전역 ops 알림, `trip_id IS NULL`로 매칭), `recent_runs`(run + trip destination + 스냅샷 요약 목록, `requested_at DESC`), `provider_stats`(`observed_at`을 KST로 변환한 날짜 단위 GROUP BY, `days` 윈도로 필터, provider별 ok/empty/blocked/error 카운트).
  - row→dataclass 헬퍼 2개(`_row_to_leg`, `_row_to_rt`) 기존 패턴에 맞춰 추가.
  - `tests/v2/test_repo_snapshots.py` 신설 (6 케이스): `test_save_and_load_snapshot_with_quotes`(LegQuote 2건·RtQuote 1건 저장 후 `flight_numbers` 리스트 포함 동일 값 복원), `test_load_snapshots_since_filter`, `test_error_snapshot_has_no_quotes`(status `error`, legs/rts 0, card_count 0), `test_last_alert_returns_latest`(trip 알림과 전역 ops 알림이 서로 섞이지 않음도 확인), `test_provider_stats_counts_by_status`(days 윈도 밖 스냅샷 미포함 확인), `test_recent_runs_includes_snapshot_summaries`(브리프 필수 케이스 외 컨트롤러 재정 2번 커버용으로 추가).
- 검증:
  - RED: `DATABASE_URL=... pytest tests/v2/test_repo_snapshots.py -v` → `6 failed` (`AttributeError: module 'flight_friend.repo' has no attribute 'save_snapshot'` 등, 구현 전 전원 AttributeError).
  - GREEN: `DATABASE_URL=... pytest tests/v2/test_repo_snapshots.py -v` → `6 passed`.
  - `DATABASE_URL=... pytest tests/v2 -v` → `24 passed`.
  - 전체 스위트: `DATABASE_URL=... pytest tests/ -v` → `113 passed`(기존 107 + 신규 6, V1/기존 V2 무변경 확인).
  - `ruff check flight_friend tests/v2` → clean (`ruff check --fix`로 import 정렬 1건·`datetime.UTC` 별칭 7건 자동 수정 후 통과, 재실행으로 테스트 무변경 확인).
- 결정 / 발견:
  - 컨트롤러 재정 1: `record_alert`/`last_alert`는 브리프의 `trip_id: int`가 아니라 `trip_id: int | None`로 구현(스키마상 `alerts.trip_id`는 이미 nullable). `trip_id IS NULL`은 `= NULL`이 되지 않으므로 분기 처리.
  - 컨트롤러 재정 2: `recent_runs`는 제안된 row shape(`{id, trip_id, destination, trigger, status, requested_at, started_at, finished_at, snapshots: [...]}`)를 그대로 사용. run당 별도 쿼리로 snapshots를 채움(브리프에 배치 최적화 요구 없음, run 개수는 `limit` 기본 50으로 소규모).
  - 컨트롤러 재정 4: `card_count`는 `len(result.legs) + len(result.rts)`로 저장(브리프에 다른 지시 없음), `error`는 `result.error` 그대로 저장.
  - `provider_stats`는 `observed_at AT TIME ZONE 'Asia/Seoul'`로 KST 변환 후 `::date`로 날짜 추출해 GROUP BY(컨트롤러 재정 3). `days` 윈도는 `now() - (%s || ' days')::interval`로 파라미터화.
  - **[Fix round 1]** `load_snapshots`/`recent_runs`의 legs/rts(또는 snapshots) 조회는 최초 구현에서 snapshot/run당 개별 쿼리(N+1)였으나, 리뷰 지적(트립이 몇 주간 최대 시간당 수집 시 1000+ snapshots → 매 페이지 로드마다 수천 개 순차 라운드트립)에 따라 `WHERE snapshot_id = ANY(%s)`/`WHERE run_id = ANY(%s)`로 로드된 id 전체에 대해 각 1회 쿼리 후 Python에서 dict로 그룹핑하는 방식으로 수정(snapshot/run별 순서는 `ORDER BY id ASC` + 원본 순서 유지로 보존). `test_load_snapshots_attaches_quotes_to_correct_snapshot`(여러 snapshot의 quote가 서로 섞이지 않고 올바른 snapshot에 붙는지 검증) 추가.
- 다음 작업자에게: Task 4로 진행. `snapshots`/`leg_quotes`/`rt_quotes`/`alerts`는 계속 append-only이므로 UPDATE 로직 추가 금지. `recent_runs(limit=3)`의 snapshots 배열(provider/kind/direction/status)은 워커에서 GF 편도 연속 실패 감지에 쓰일 예정이니 필드명 변경 시 주의.

## 2026-09-28 — Claude Code — Task 4: 항공사 정규화 · 항공편 식별키

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (이 항목이 포함된 커밋)
- 한 일:
  - `flight_friend/providers/__init__.py` 신설(빈 패키지 마커).
  - `flight_friend/providers/airlines.py` 신설: `normalize_airline(name)`(대소문자 무시·공백 전부 제거 후 사전 조회, 모르면 `None`), `airline_iata(name, flight_numbers)`(편명 있으면 첫 편명에서 캐리어 코드 추출 — `"RS 727"` → `"RS"`, 정확히 영숫자 2자일 때만 채택, 아니면 이름으로 폴백 → 이름 정규화 실패 시 `"?" + 공백 제거한 name"`), `flight_key(date_, dep_airport, arr_airport, dep_time, arr_time, stops, airline)`(`"YYYY-MM-DD|DEP|ARR|dep_time|arr_time|stops|airline"`, `stops is None`이면 `"?"`).
  - 매핑 사전(`_AIRLINE_IATA`)에 V1 `collector_google_flights._AIRLINE_IATA` 전체(V1 파일은 무변경, 값만 복사) + 브리프 §13 실측 표기 차이 12쌍 전부 반영. `한 에어 시스템`은 의도적으로 매핑하지 않음(발권사이지 운항사가 아니므로).
  - `tests/v2/test_airlines.py` 신설(8 케이스): `test_normalize_variants`(12쌍 전부 양쪽 표기가 동일 코드로 정규화되는지), `test_normalize_unknown_returns_none`(`한 에어 시스템` 포함), `test_airline_from_flight_number_wins`, `test_airline_iata_falls_back_to_name_when_no_flight_number`, `test_airline_iata_falls_back_to_unknown_marker`, `test_flight_key_without_flight_number`(서로 다른 미지 항공사가 다른 키로 끝나는지), `test_flight_key_format`, `test_flight_key_stops_none_becomes_question_mark`.
- 검증:
  - RED: `DATABASE_URL=... pytest tests/v2/test_airlines.py -v` → `ModuleNotFoundError: No module named 'flight_friend.providers.airlines'` (collection error, 8건 전부 수집 실패).
  - GREEN: `DATABASE_URL=... pytest tests/v2/test_airlines.py -v` → `8 passed`.
  - 전체 스위트: `DATABASE_URL=... pytest tests/ -q` → `122 passed`(기존 114 + 신규 8, V1/기존 V2 무변경 확인).
  - `ruff check flight_friend tests/v2` → 최초 실행 시 `F601`(딕셔너리 키 `"티웨이항공"` 중복 리터럴, V1 매핑과 §13 매핑 양쪽에 존재) 지적 → §13 쪽의 중복 항목 제거 후 재실행 clean.
- 결정 / 발견:
  - `airline_iata`의 편명 캐리어 코드 검증은 "공백 이전 부분이 영숫자 정확히 2자"만 채택(정규식 `^[0-9A-Za-z]{2}$`) — 그 외(3자 이상, 특수문자 등)는 무시하고 이름 기반 폴백으로 떨어짐. 브리프 §Controller notes 그대로.
  - `normalize_airline`은 키/입력 양쪽에 `"".join(s.lower().split())`를 적용해 사전을 조회 시점에 매번 정규화하지 않도록 모듈 로드 시 `_NORMALIZED_AIRLINE_IATA`를 미리 빌드.
  - 본 모듈은 실패를 항상 `?`-접두 미지 키(고유값)로 떨어뜨려 서로 다른 미지 항공사가 절대 같은 `flight_key`로 병합되지 않게 함 — 오매칭보다 중복을 택하는 태스크 원칙 준수.
- 다음 작업자에게: Task 5로 진행. V1 `_AIRLINE_IATA`는 이 커밋에서 손대지 않았음(그대로 유지, V1은 Task 17에서 은퇴 예정). `flight_friend/providers/airlines.py`의 매핑 사전에 새 항공사 표기를 추가할 때도 동일 IATA 코드에 중복 키 리터럴이 생기지 않도록 주의(ruff `F601`).

## 2026-09-28 — Claude Code — Task 5: Google Flights 어댑터

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (이 항목이 포함된 커밋)
- 한 일:
  - `flight_friend/providers/google_flights.py` 신설:
    - `build_oneway_url(dep, arr, date_)`/`build_roundtrip_url(dep, arr, out_date, ret_date)` — 템플릿 없이 protobuf `tfs`를 직접 생성(스펙 §5.2/§13). outer 필드(`1:28,2:2,3:<FlightData>…,8:1,9:1,14:1,16:{08 ff×9 01},19:<2 편도|1 왕복>`)·FlightData(`2:date,13:{1:1,2:dep},14:{1:1,2:arr}`)는 스펙 부록의 실측 tfs(`CBwQAhoe…`)를 바이트 단위로 역산해 검증 후 그대로 구현. 왕복은 FlightData 2건(출국 dep→arr, 귀국 arr→dep)을 필드3에 반복.
    - `build_booking_url(card, dep, arr, date_str)` — V1 `_build_booking_tfs`/`_build_booking_url`을 그대로 이전(로직 무변경, 이름만 `_build_booking_url`→`build_booking_url`로 공개).
    - `extract_js()`/`parse_cards(html)` — V1 `_extract_js`/`_parse_flight_cards` 그대로 이전.
    - `make_scroll_js()` — V1 `crawler_utils.make_scroll_js` 그대로 이전.
    - `cards_to_legs(cards, date_, dep, arr, search_url)` — 카드별 `airline_iata(card["airline"], card["flight_numbers"])`로 항공사 결정, dep/arr 공항은 카드 값 우선·없으면 인자로 폴백, `dep_time`/`arr_time` 없는 카드는 skip, `flight_key`로 dedupe(동일 키면 최저가 유지), 가격 오름차순 반환.
    - `cards_to_rts(cards, out_date, dep, arr)` — 왕복 페이지 카드(가격=왕복 총액)를 출국편 `flight_key`로 동일하게 dedupe·정렬.
    - `search_oneway(crawler, dep, arr, date_)`/`search_roundtrip(crawler, dep, arr, out_date, ret_date)` — 브리프 §9.2 시그니처 그대로(추가 인자 없음). `time.perf_counter()`로 `seconds` 측정, `CrawlerRunConfig`는 `_default_config()` 안에서 import. 카드>0→`ok`, 카드 0 + HTML에 `unusual traffic`/`sorry/index`/`recaptcha`(대소문자 무시)→`blocked`, 카드 0→`empty`, `arun` 예외 또는 `result.success=False`→`error`(메시지 보존). `captcha` 단독 문자열은 차단 판정에 쓰지 않음(스펙 §9.2 — 정상 페이지에도 존재).
  - `tests/v2/fixtures/gf_cards.html` 신설 — `<div id="__fl__">` JSON, ICN→FUK 2026-10-21 카드 4건(에어서울/제주항공/진에어×2, 진에어 카드는 완전 중복).
  - `tests/v2/test_google_flights.py` 신설(6 케이스, 브리프 Step1 그대로): URL 구조(base64 디코드해 날짜/공항/trip-type 바이트 직접 확인), 왕복 2-leg+trip=1, fixture 파싱(4건), dedupe(진에어 중복 2장→1건), 가격순 정렬+편명 기반 IATA, status 매핑(ok/blocked/empty/error, `captcha` 단독은 empty로).
- 검증:
  - RED: `flight_friend/providers/google_flights.py`를 임시로 빼고 `DATABASE_URL=... pytest tests/v2/test_google_flights.py -v` → `ModuleNotFoundError: No module named 'flight_friend.providers.google_flights'`(collection error, 6건 전부 수집 실패).
  - GREEN: 복원 후 동일 명령 → `6 passed`.
  - 전체 스위트: `DATABASE_URL=... pytest tests/ -q` → `128 passed`(기존 122 + 신규 6, V1/기존 V2 무변경 확인). [Fix round 1] 테스트 1건 추가 후 `129 passed`.
  - `ruff check flight_friend tests/v2` → clean.
  - 별도 수동 확인: fixture로 `search_roundtrip`도 fake crawler로 실행해 `status="ok"`, `rts` 3건(중복 dedupe 반영) 생성 확인(브리프 Step1엔 없지만 왕복 경로 자체가 안 죽는지 점검용).
- 결정 / 발견:
  - **crawl4ai 미설치 환경에서 status-mapping 테스트를 어떻게 통과시킬지 [Fix round 1로 수정됨]**: 최초 구현은 `search_oneway`/`search_roundtrip`에 선택적 `config` 인자를 추가해 테스트가 `CrawlerRunConfig` import를 우회하게 했다. 이 방식은 브리프가 요구한 게 아니라 디스패치 노트의 제안이었고, Task 10(워커)이 브리프 그대로의 시그니처(`crawler, dep, arr, date_`)를 소비하므로 리뷰에서 지적되어 컨트롤러 재정으로 제거했다. 현재(수정 후) 방식: 공개 시그니처는 `config` 없이 브리프 그대로 유지하고, crawl4ai 없이 상태 분기만 검증하려는 테스트는 `monkeypatch.setattr(google_flights, "_default_config", lambda: <fake config>)`로 내부 헬퍼를 직접 대체한다(`test_status_mapping`). 별도로 monkeypatch 없이 실제 `_default_config()` → `ImportError` → `status="error", error="crawl4ai not installed", seconds=0.0` 경로를 검증하는 `test_search_oneway_errors_when_crawl4ai_missing`을 추가해, 이 프로젝트 테스트 venv에 crawl4ai가 실제로 없는 상태에서 그 경로가 동작함을 자동으로 확인한다.
  - outer/FlightData protobuf 필드 값은 브리프 문구뿐 아니라 프롬프트에 인용된 실측 tfs(`CBwQAhoeEgoyMDI2LTEwLTIxagcIARIDSUNOcgcIARIDU0hJQAFIAXABggELCP___________wGYAQI`)를 직접 base64 디코드해 바이트 단위로 역산·대조(필드19 tag가 2바이트 varint(`\x98\x01`)이고 값 `\x02`=편도인 것까지 확인) — 브리프 §5.2 문구와 실측이 정확히 일치함을 재확인 후 구현.
  - `cards_to_rts`는 브리프에 dedupe 명시가 없었지만(§9.2엔 "출국편 키로"만 명시) `cards_to_legs`와 동일하게 `flight_key` 기준 최저가 dedupe + 가격 오름차순 정렬을 적용 — 왕복 페이지도 동일 카드 중복 추출 현상(스펙 §13 "SHI 각 1, 페이지 내 중복 추출 존재")이 있을 수 있어 방어적으로 일관 처리. 필요하면 다음 task에서 재정 가능.
  - `Crawler`/`CrawlResult`는 `typing.Protocol`로 정의(브리프 지시대로 `Any` 미사용). `_classify`는 `Literal["ok","blocked","empty"]`를 반환하도록 타입해 `ProviderResult(status=...)` 호출부의 `# type: ignore[arg-type]` 2건을 제거(Fix round 1).
- 다음 작업자에게: Task 6으로 진행. `search_oneway`/`search_roundtrip`는 브리프 §9.2 시그니처 그대로(`crawler, dep, arr, date(s)`, 추가 인자 없음) — Fix round 1에서 최초의 선택적 `config` 인자를 제거했으니 이 함수들을 호출/재정의할 때 그 인자가 없다고 가정할 것. `build_booking_url`은 V1과 동일하게 편명 정규식이 매치 안 되거나 `segment_airports` 길이가 안 맞으면 `None`을 반환(그대로 유지).

## 2026-09-29 — Claude Code — Task 6: 도메인 — 갱신 스케줄
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(v2): refresh schedule rules`
- 한 일: `flight_friend/domain/schedule.py` (refresh_interval, freshness_window, days_to_departure, is_due, cooldown_remaining) + `tests/v2/test_schedule.py`. 이전 구현자가 남긴 미커밋 파일을 검토해 유지하고 `__init__.py`와 테스트 3건(주기 경과, archived, KST 날짜 경계) 추가, ruff 지적 2건 수정.
- 검증: schedule.py 없이 pytest → ModuleNotFoundError(RED), 복구 후 12 passed. 전체 `pytest tests` 141 passed, ruff clean.
- 결정 / 발견: 티어 값(6h/2h/1h, 60/14일)은 모듈 상수로 분리(잠정치, 실측 후 재조정). is_due의 "오늘"은 now를 Asia/Seoul로 변환한 날짜. MANUAL_COOLDOWN은 config에서 import.
- 다음 작업자에게: Task 7 진행.

## 2026-09-29 — Claude Code — Task 7: 도메인 — 현재 편도 병합 · 선호 조건 · 조건 밖 힌트
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, feat(v2): current leg merge, preferences and near-miss hint
- 한 일: `flight_friend/domain/results.py` 추가 — `current_legs`(제공자·방향별 최신 ok 편도 스냅샷만, flight_key 병합, stale 제외 best), `violations`, `near_miss`. 테스트 16개(`tests/v2/test_results_legs.py`).
- 검증: `pytest tests -q` 전체 통과, `ruff check flight_friend tests/v2` clean.
- 결정 / 발견: stale은 `observed_at < now - window`(경계는 fresh). 병합 대표 leg는 최저가 제공자(동가면 제공자명 사전순). near_miss는 조건 내 반대 방향 최저가가 있는 방향만 후보. `max_price`는 Task 8.
- 다음 작업자에게: Task 8이 같은 `results.py`에 조합 함수를 추가한다.


## 2026-09-29 — Claude Code — Task 8: 도메인 — 조합 · 파레토 대표 후보 · 왕복 참고가
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, feat(v2): combos, pareto candidates and round-trip reference
- 한 일: `flight_friend/domain/results.py`에 `stay_minutes`, `Candidate`, `in_condition`, `pareto_candidates`, `cheapest_combo`, `RtReference`, `rt_reference` 추가. 테스트 12개(`tests/v2/test_results_combos.py`).
- 검증: 구현 전 pytest → ImportError(RED), 구현 후 12 passed. 전체 `pytest tests` 169 passed, ruff clean.
- 결정 / 발견: 파레토 limit 초과 시 첫·끝 고정 + 가격 균등 목표에 가장 가까운 미선택 항목(동률이면 저가 쪽). rt_reference는 W 밖 스냅샷 무시(`observed_at < now - window`), 편도 합은 주어진 모든 편(조건 무관)의 항공사별 최저가. 시각 계산은 naive datetime(현지 시각).
- 다음 작업자에게: Task 9 진행.

## 2026-09-29 — Claude Code — Task 9: 도메인 — 추적 값 · 통계 · 알림 판정
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, feat(v2): tracking series, stats and alert rules
- 한 일: `flight_friend/domain/tracking.py` 추가 — `run_values`(run별 스냅샷만, W 무시), `daily_series`(KST 날짜별 최저), `tracking_stats`, `should_alert_new_low`, `should_alert_target`. 테스트 14개(`tests/v2/test_tracking.py`).
- 검증: 구현 전 pytest → ModuleNotFoundError(RED), 구현 후 14 passed. 전체 `pytest tests` 183 passed, ruff clean.
- 결정 / 발견: 알림 임계는 `drop >= ALERT_DROP_KRW or drop >= ALERT_DROP_PCT * reference` 공통 함수. 하루 최저 combo 동률이면 먼저 관측된 run의 partial 사용. new_low의 이전 최저는 `series[:-1]`(마지막 = 오늘).
- 다음 작업자에게: Task 10 진행. `current`는 호출자가 Task 7/8로 W를 적용해 계산해서 넘겨야 한다.

## 2026-09-29 — Claude Code — Task 10: search-worker
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, feat(v2): search worker with scheduler and alerts
- 한 일: `flight_friend/worker.py` 추가 — `execute_run`(oneway out/in + roundtrip을 gather 동시 실행, 스냅샷 3개 저장, 예외 시 error), `schedule_due_trips`, `evaluate_alerts`(new_low/target, 발송 성공 시에만 record_alert), `evaluate_ops`(최근 3 run GF oneway 전부 비ok, 6시간 쿨다운), `main_loop`(crawl4ai는 함수 내부 import, 반복마다 예외 로깅 후 계속). `domain/tracking.py`에 `current_value` 추가. 테스트 `tests/v2/test_worker.py` 9개 + tracking 1개.
- 검증: 구현 전 pytest → ModuleNotFoundError(RED), 구현 후 통과. 전체 `pytest tests` 통과, `ruff check flight_friend tests/v2` clean, crawl4ai 없이 `import flight_friend.worker` 성공.
- 결정 / 발견: 알림 메시지 끝에 공백 + `/trips/{id}`. new_low 퍼센트는 `series[:-1]` 최저 대비. `main_loop`은 테스트하지 않음(1분 주기 유지보수는 monotonic 시계).
- 다음 작업자에게: `flight_monitor.notifier.send_alert`는 Task 17에서 이동 예정. Task 11 진행.


## 2026-09-29 — Claude Code — Task 11: API — views · 엔드포인트
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / feat(v2): trip API and views
- 한 일: `flight_friend/api/{views,main}.py` — views(Service, dict 빌드, FastAPI 무의존) + main(Router, 검증/에러 매핑). `httpx` requirements 추가. `tests/v2/test_api.py` 17개.
- 검증: `pytest tests/v2` 121 passed, `pytest tests` 210 passed, ruff clean.
- 결정 / 발견 (프론트 types.ts 기준 JSON, 날짜/시각은 ISO 문자열, 시각은 aware — DB 세션 tz라 +09:00일 수 있음):
  - `GET /api/trips` → `[{id, destination, out_date, ret_date, days_to_departure, tracking, current, current_observed_at, change_vs_start_pct, archived}]`
  - `POST /api/trips` → 201 `{id, run_id}`; 422(코드 `^[A-Z]{3}$`, ret>out, out>=KST 오늘). body `{destination, out_date, ret_date, prefs?, target_price?}`
  - `GET/PATCH /api/trips/{id}` → `{trip:{id, origin, destination, out_date, ret_date, adults, cabin, prefs, target_price, tracking, archived, days_to_departure, created_at}, run:{id,status,requested_at}|null, providers:[{provider,status,observed_at,last_ok_at}], stats:{current,start,start_day,low,low_day,median,days,comparable}, legs:{out:[MergedLegView],in:[...]}, candidates:[{out_flight_key,in_flight_key,price,stay_min}], near_miss:{direction,flight_key,violated,combo_price,saving}|null, rt_reference:[{airline_iata,rt_min,ow_sum,diff}], window_minutes}`
  - `MergedLegView` = `{flight_key, dep_time, arr_time, airline_name, airline_iata, flight_numbers, stops, duration_min, dep_airport, arr_airport, best_price, best_provider, in_condition, violations, prices:[{provider,price,observed_at,booking_url,stale}]}`
  - PATCH body `{prefs?, tracking?, target_price?}`: `target_price: null`=해제, 생략=유지. prefs는 통째 교체(`Preferences.to_dict()` 형태, window는 `[from,to]`).
  - `POST /api/trips/{id}/runs` → 202 `{run_id}` (열린 run 있으면 그 id) / 429 `{retry_after_seconds}`
  - `GET /api/runs/{id}` → `{id, status, snapshots:[{provider,kind,direction,status}]}`
  - `GET /api/trips/{id}/history` → `[{day,combo,out_min,in_min,partial}]`
  - `GET /api/admin/runs` → recent_runs(시각 ISO), `GET /api/admin/providers?days=7` → `[{provider,day,total,ok,empty,blocked,error}]`
  - `GET /healthz`; 비-API 경로는 `flight_front/web/dist` SPA fallback (dist 없으면 미등록).
- 다음 작업자에게: 프론트(Task 12~)는 위 형태를 `types.ts`로. 알 수 없는 id는 404. `prices[].stale`이면 best_price 제외됨(전부 stale이면 best_price null).

## 2026-09-29 — Claude Code — Task 12: 프론트 — 앱 셸 · Trip 목록 · 새 Trip
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, `feat(v2-web): app shell, trip list and new trip form`
- 한 일:
  - V1 컴포넌트 삭제(ThemeToggle·PriceChart만 유지), `types.ts`/`api.ts`/`utils.ts`를 V2 전용으로 재작성 (`formatWon` 추가, `STALE_HOURS`·`normalizeTime` 제거).
  - `pages/TripList.tsx`, `pages/NewTrip.tsx` 신규, `App.tsx` 라우트: `/`, `/trips/new`, `/trips/:id`(placeholder), `/admin`(placeholder). 내비는 브랜드 + "새 여행"만.
- 검증: `npm run build` 통과; uvicorn :8765 + headless Chromium으로 SPA 렌더(목록 행·새 여행 폼) 확인, 390px iframe에서 가로 스크롤 없음; curl로 trip 생성/목록/422 확인; `pytest tests/` 211 passed.
- 결정 / 발견: PriceChart가 V1 `fetchPriceHistory`/`PriceHistoryPoint`에 의존해 tsc 통과를 위해 이 둘만 V1 잔재로 유지 (Task 13에서 PriceChart 교체 시 제거). vite dev proxy는 8000 그대로.
- 다음 작업자에게: Task 13에서 `/trips/:id` 상세 구현, `types.ts`의 V1 잔재 두 타입과 `api.ts`의 `fetchPriceHistory` 제거.

## 2026-09-29 — Claude Code — Task 13: 프론트 — Trip 화면: 상태 헤더 · 확인 버튼 · 추적 요약 · 차트
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(v2-web): trip status header, run polling and tracking summary`
- 한 일: `TripPage`(trip/run 상태 소유, 2.5초 폴링, done/error 시 getTrip 1회 재조회로 일괄 교체, 429 쿨다운 카운트다운), `StatusHeader`, `TrackingSummary`, `HistoryChart`(기본 접힘·선 토글·partial 속 빈 점), `providers.ts`; App 라우트 연결; V1 잔재(`PriceChart.tsx`, `fetchPriceHistory`, `PriceHistory*` 타입) 삭제.
- 검증: `npm run build` 통과. 실제 API + headless Chromium(390px)로 헤더/요약/차트 토글/버튼(429 쿨다운 → queued 진행 표시 → DB에서 run 완료 → 결과 교체) 확인, 가로 스크롤 없음. `pytest tests/` 211 passed.
- 결정 / 발견: `dday`를 utils.ts에 추가(TripList의 로컬 복사본은 그대로 둠). 개발 DB의 trips를 TRUNCATE 후 스모크용 2건 시드.
- 다음 작업자에게: Task 14는 TripPage에 결과 컴포넌트를 추가 (`trip` 상태 + setTrip 전달). 빈 상태 진행 표시(`RunProgress`)는 TripPage 안에 있음.

## 2026-09-29 — Claude Code — Task 14: 프론트 — Trip 화면: 결과 영역
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(v2-web): trip results, candidates and selection bar`
- 한 일: `FilterBar`(prefs 편집 -> `patchTrip` 전체 prefs, 400ms 디바운스/토글 즉시), `Candidates`, `NearMissHint`, `LegList`, `LegCard`, `SelectionBar`, `Results`, `TripPage`(선택 상태 소유·TripView 교체 시 유지), `utils.stayMinutes/formatStay`, `HistoryChart` refreshKey 재조회(Task 13 리뷰 이월).
- 검증: `npm run build` 통과, `pytest tests/` 211 passed. 브라우저(headless Chromium, 실제 API, FUK급 시드 출국 40/귀국 35): 필터 변경 즉시 반영(재검색 없이 PATCH만), 후보 클릭 선택 동기화, near-miss 문구 + [보기], 모바일 390px 탭·가로 스크롤 없음, 선택 바 합계/체류/예약 링크/rt 줄(저렴), 차트 refetch. 코드 읽기로만 확인: stale `오래됨`·`확인가 없음` 카드, rt `비쌈`, 예약 URL null 숨김, 다크 모드.
- 결정 / 발견: `NearMissView.violated`는 문자열 하나(백엔드 그대로) — types.ts의 `string[]` 오류 수정. 편 dep/arr 시각은 ISO가 아니라 현지 "HH:MM".
- 다음 작업자에게: Task 15는 Admin 화면. 개발 DB는 비어 있음(스모크 시드 삭제).
- Task 14 Fix round 1: FilterBar 언마운트/trip 전환 시 in-flight PATCH 무효화(seq++) + TripPage onApplied trip id 가드, `RtReference.ow_sum/diff` nullable, LegCard 선택 영역을 `<button aria-pressed>`로(▾ 별도 버튼), 선택 유지 양쪽 독립. build 통과, 브라우저에서 후보 선택·Enter/Space 선택 확인(키 소실 독립 폴백은 코드로만).

## 2026-09-29 — Claude Code — Task 15: 프론트 — /admin
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / feat(v2-web): admin runs and provider health
- 한 일: `pages/Admin.tsx` 추가(최근 실행 표 + 제공자별 일자 성공률, 7/14/30일 선택, 새로고침), App.tsx의 `/admin` 자리표시자 교체(내비 미노출). `types.ts`의 `AdminRow`를 서버 shape에 맞는 `AdminRun`/`ProviderDay`로 교체, api.ts 반환 타입 갱신.
- 검증: `npm run build` 통과; pytest 211 passed. 브라우저 확인(headless Chromium, 실제 API + 시드 데이터, 1200px/390px): 실행 표·스냅샷 배지·Trip 링크·제공자별 일자 표·기간 선택·새로고침·오류 상태·390px 가로 스크롤 없음. 코드만 읽고 확인: 로딩/빈 상태 문구, 알 수 없는 status 대체 표시, 다크 모드.
- 결정 / 발견: `recent_runs`는 snapshots.error 메시지를 내려주지 않아 실패 사유는 status(차단 의심/결과 없음/오류)까지만 표시.
- 다음 작업자에게: Task 16. 서버는 종료했고 개발 DB는 비어 있음.

## 2026-09-29 — Claude Code — Task 16: 배포 연결 · 문서
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `chore(v2): wire worker service, deploy and AGENTS.md for V2`
- 한 일: compose에 `worker` 서비스(Dockerfile.collector, profile full, 상주) 추가·app 헬스체크 `/healthz`; Dockerfile CMD → `flight_friend.api.main:app`; deploy.yml readiness를 `/healthz`로, worker를 app 헬스체크 후 빌드·기동(collector 빌드 제거); CI ruff 0.16.9 고정 + httpx 설치 + `ruff.toml`에 V1 경로 제외; 아키텍처 테스트 V2 규칙 4개; AGENTS.md V2 재작성.
- 검증: ruff 0 errors, pytest 전체, npm run build, compose config, YAML 파싱 (보고서 참고).
- 결정 / 발견: deploy의 `up -d`를 `up -d app mcp caddy`로 좁힘(전체 `up -d`는 미빌드 worker를 헬스체크 전에 인라인 빌드하게 됨). collector/mcp 서비스는 Task 17까지 유지.
- 다음 작업자에게: **사용자가 OCI에서 V1 수집 cron과 spike cron을 제거해야 한다.** 머지 시 자동 배포되며 worker가 처음 기동한다. Task 17에서 V1 코드·collector/mcp 서비스·ruff 제외 목록·`flight_monitor.notifier` 이동 처리.
- Task 16 Fix round 1: `init_schema()`를 API lifespan + worker 시작에서 호출(advisory lock), `/healthz`가 `schema_ready()` 실패 시 503, ruff `./main.py`로 V2 main 린트 복구, AGENTS.md 스키마 진입점 정정, deploy에 worker running 체크 추가. ruff 0 errors, pytest 217 passed.

## 2026-09-29 — Claude Code — 최종 리뷰 수정
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `fix(v2): classify blocked/empty GF pages...`, `fix(v2): worker run timeout...`, `fix(v2): reject inverted time windows...`, `fix(v2-web): trip settings...`
- 한 일 (최종 리뷰 항목 1~11):
  1. GF `wait_for`를 카드 OR 차단 표지 OR 결과없음 문구로 확장, 타임아웃성 `success=False`는 받은 HTML로 blocked/empty 분류(네비게이션 오류 `net::ERR_*`만 error). 결과없음 문구는 라이브 GF 미검증 추정.
  2. `run_with_timeout`(RUN_TIMEOUT 3분)으로 멈춘 크롤 차단 → run error + 크롤러 재생성. `evaluate_ops`는 finished run 최근 3건만, 스냅샷 없는 error run은 실패로 계산.
  3. Trip 페이지에 `TripSettings`(추적 on/off, 목표가 저장/비우면 해제, id 불일치 응답 무시).
  4. 추적 꺼짐/보관/지난 출국일 Trip은 `evaluate_alerts` 건너뜀.
  5. 알림에 절대 Trip URL(`PUBLIC_BASE_URL` → `https://$DOMAIN` → 상대경로), 현지 체류시간, 가는편/오는편 예약 URL 추가. compose worker env · `.env.example` 갱신.
  6. HH:MM 아닌 시각 카드 제외. 7. 검색 공항과 다른 dep/arr 카드 제외.
  8. `providers.ts` 기본 제공자에서 naver 제거. 9. 시간대 시작>끝을 API 422 + FilterBar/NewTrip 인라인 메시지로 거부.
  10. AGENTS.md `init_schema()`. 11. vite `/ws` 프록시 제거.
- 검증: ruff 0 errors, pytest 232 passed, `npm run build` 통과. 브라우저(headless Chromium, 실제 API): 항목 3(토글/목표가 저장·비우기·새로고침 유지·390px 가로 스크롤 없음)과 9의 NewTrip 메시지 확인. 코드만 읽고 확인: 항목 8, 9의 FilterBar 메시지, 항목 1의 실제 GF 동작(fake crawler 테스트만), 항목 2의 실제 브라우저 재기동(crawler.close/start), 항목 5의 실제 발송.
- 결정 / 발견: 서버 종료, 개발 DB 비어 있음.
- 다음 작업자에게: Task 17(사용자 게이트) 및 사용자의 OCI 서버 작업(V1 수집 cron·spike cron 제거). 배포 시 `.env`에 `PUBLIC_BASE_URL` 설정 권장.

## 2026-09-30 — Claude Code — Task 17: V1 은퇴
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (master `c889adf`에서 재시작) / `chore: retire V1 code (tagged v1-final)`
- 한 일:
  - V1 기준점은 V2 시작 직전 커밋 `d8e0422` (`v1-final` 태그는 사용자 결정으로 생략).
  - `flight_monitor/notifier.py` → `flight_friend/notifier.py` 이동 (V1 전용 `notify()` 제거, `send_alert` 등만 유지), 테스트는 `tests/v2/test_notifier.py`로.
  - 삭제: `main.py`, `diagnosis_agent.py`, `mcp_server.py`, `Dockerfile.mcp`, `scripts/*`(V1), `flight_monitor/`, `flight_front/api/`, `flight_front/__init__.py`, V1 테스트 8개.
  - compose에서 `collector`·`mcp`·`redis` 서비스와 app의 `/hostfs` 마운트·`REDIS_URL` 제거 (V2는 redis·hostfs 미사용). Caddyfile `/mcp` 라우트 제거, deploy.yml에서 mcp 빌드·태깅·헬스체크 제거.
  - `flight-friend` MCP 서버가 사라지므로 이를 설정하던 SessionStart 훅(`.claude/hooks/session-start.sh`)과 `.claude/settings.json` 삭제.
  - requirements에서 V1 전용 패키지(amadeus, mcp, redis, anthropic, psutil, aiofiles) 제거. `Dockerfile.collector` CMD를 worker로.
  - `ruff.toml` V1 제외 목록 삭제. 아키텍처 테스트는 V1 규칙 삭제, providers/db/repo의 웹 프레임워크 금지를 V2 규칙에 추가.
  - `scripts/v1_freeze.sql`: V1 테이블 9개 + `v_best_observed` 뷰 + `record_price_change()` 함수를 `v1` 스키마로 이동 (함수는 search_path=v1 고정). 트랜잭션, 멱등.
  - AGENTS.md / ISSUES.md / TODOS.md를 V2 기준으로 갱신.
- 검증: pytest 147 passed (V1 테스트 85개 삭제분 제외), `ruff check .` 통과, `npm run build` 통과. freeze SQL은 V1 `init_db()` + V2 `init_schema()`로 만든 임시 DB에서 실행: public에 V2 6개만 남음, v1에 9개, 재실행 오류 없음, 이동 후 `v1.flight_legs` UPDATE 시 트리거가 `v1.price_events`에 기록됨.
- 결정 / 발견: `readme.md`와 CLAUDE.md 포트폴리오는 V1 기준 서술이 남아 있음 — 갱신 여부는 사용자 결정.
- 다음 작업자에게: 서버에서 freeze SQL 실행 전 백업 필수. M2 Naver spike.
- Task 17 추가 (사용자 요청): `tests/v2/*` → `tests/`로 평탄화(`tests/fixtures/` 포함), 파일마다 있던 `sys.path.insert`를 `tests/conftest.py` 한 곳으로. autouse fixture 이름 `v2_db` → `clean_db`, `pytest.mark.no_db` 모듈은 DB 초기화를 건너뜀(`test_architecture.py`는 DB 없이 4 passed 확인). pytest 147 passed, ruff 0.16.9 clean. CI lint 실패(`notifier.py` import 순서 I001)는 로컬 ruff가 0.15.8이었던 탓 — 로컬 검증은 `python -m ruff`(0.16.9)로.

## 2026-09-30 — Claude Code — Naver spike 시작
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (master `2705921`에서 재시작) / `chore(spike): naver page and API capture script`
- 한 일: `scripts/naver_spike.py` — 편도 검색 페이지를 열어 최종 DOM·스크린샷·naver 도메인 XHR/fetch 요청과 JSON 응답을 저장하고, V1 셀렉터 적중 수·가격 텍스트 수·차단 문구·큰 JSON 응답을 요약한다. 목적: DOM 셀렉터 재작성 vs 내부 API 중 복구 경로 결정, 편명·예약 링크 확보 가능성 확인 (스펙 §11). 일회성이라 M2 계획 후 삭제.
- 검증: 이 세션에서는 네트워크 정책이 `flight.naver.com`을 막아(`ERR_TUNNEL_CONNECTION_FAILED`) 산출물 생성 경로까지만 확인. 실측은 OCI에서.
- 다음 작업자에게: 사용자의 OCI 실행 결과(`summary.txt`, `requests.jsonl`)로 경로 결정 → M2 계획.
- Naver spike 결과 (같은 날, 사용자가 세션 네트워크를 열어 줌): 내부 API `searchFlights`(SSE)를 브라우저 없이 직접 호출해 편명·시각·파트너별 요금 수신. V2 GF 파서 결과와 flight_key 40/40 일치. 예약 딥링크 없음, 조건부(카드) 요금과 코드셰어 중복 존재, 도착 시각 1분 흔들림 1건. 상세는 스펙 §13.1. `scripts/naver_spike.py`를 직접 API 프로브로 교체 (OCI 한국 IP 확인용). 세션 Chromium이 에이전트 프록시 CA를 신뢰하도록 NSS DB(`~/.pki/nssdb`)에 `/root/.ccr/agent-proxy-ca.crt` 등록함 — 새 컨테이너에서는 다시 필요.
- 다음 작업자에게: M2 설계 결정 필요 — (1) 표시 가격 기준 A01 vs 조건부 포함, (2) 코드셰어 처리, (3) 시각 흔들림 대응, (4) OCI에서 API 동작 확인.
- Naver 예약 딥링크 확인: `/detail/...&selectedFlight=1:{itineraryId}:{fareType}:HK:{항공사}:` 로 판매사 선택 페이지가 열림 (fareType 필수). 헤드리스 기본 UA에서는 Naver가 결과를 안 그림 — 데스크톱 UA 필요. 사용자 M2 결정 4건을 스펙 §13.1 끝에 기록. 다음: M2 설계.

## 2026-09-30 — Claude Code — M2 설계 (brainstorming)
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `docs: M2 Naver provider design`
- 한 일: spike 결과로 M2 설계 문서 작성. 결정: 조건 없는(A01)·조건부 가격 이중 보관, 계산은 조건 없는 가격 기준, 코드셰어 제외, 편명 보조 매칭(시각 차이는 GF 우선으로 조용히 합침), Naver 왕복 수집, API만 사용(막히면 실패로 드러냄), 견적 행에 cond_* 칸 추가, 판매사 선택 딥링크, 상세 기본 펼침 + 큰 토글(FE 대개편 예정이라 최소 변경).
- 다음 작업자에게: 사용자 설계 검토 후 writing-plans로 M2 구현 계획. 첫 task는 OCI 확인 게이트.
- M2 구현 계획 작성: 9 tasks (1 OCI 게이트 → 2 cond 칸 → 3·4 Naver 편도·왕복 → 5 병합 → 6 왕복 참고가·API → 7 worker·ops → 8 화면 → 9 마무리). 테스트 fixture `tests/fixtures/naver_oneway_icn_fuk.sse`(부분·최종 2줄, 매핑 8: 코드셰어 1·경유+sameFare 1 포함), `naver_roundtrip_icn_fuk.sse`(조합 6: 코드셰어 1)는 spike 실응답을 잘라 만듦 — 계획의 기대값이 이 파일 기준.


## 2026-09-30 — Claude Code — M2 Task 2: 조건부 가격 칸
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(m2): conditional price columns on quotes`
- 한 일: `LegQuote.cond_price/cond_label/cond_booking_url`, `RtQuote.cond_total_price/cond_label`(기본 None) 추가, `init_schema`에 `ADD COLUMN IF NOT EXISTS` 5개, `save_snapshot`/`_row_to_leg`/`_row_to_rt` 매핑, `record_alert` kind 타입 `str`로 확대. 아직 아무도 쓰지 않아 M1 동작 불변.
- 검증: `pytest tests/ -q` 150 passed, `python -m ruff check .` 통과.
- 다음 작업자에게: Task 3(Naver 편도 provider)에서 cond_* 채우기.

## 2026-09-30 — Claude Code — M2 Task 3: Naver provider (편도)
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(m2): naver provider oneway`
- 한 일: `providers/naver.py`(`search_oneway`, `build_booking_url`, `build_search_url`, 내부 `_post_search`/`_itinerary_ok`/`_fares`), `config.py`에 `NAVER_ONEWAY_TIMEOUT`(45)/`NAVER_ROUNDTRIP_TIMEOUT`(60), `tests/test_naver.py`(fixture 기반, MockTransport).
- 검증: `pytest tests/ -q` 통과, `python -m ruff check .` 통과.
- 다음 작업자에게: Task 4(왕복)는 `_post_search`/`_itinerary_ok`/`_fares` 재사용. 부분 완료 스트림은 status ok + error `"partners 3/20"`.

## 2026-09-30 — Claude Code — M2 Task 4: Naver provider (왕복)
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(m2): naver provider roundtrip`
- 한 일: `naver.py`에 `search_roundtrip`(RT body, `itineraryIds` "가는편-오는편" 분리, 양쪽 `_itinerary_ok`, 조건부 가격은 `_fares` 재사용) 추가. 같은 가는편을 공유하는 조합은 dedupe하지 않고 total_price 오름차순 정렬. 테스트 3개 추가.
- 검증: `pytest tests/ -q` 통과, `python -m ruff check .` 통과.
- 다음 작업자에게: Task 5(병합)에서 RtQuote는 `out_flight_key` 중복 가능함에 유의.

## 2026-09-30 — Claude Code — M2 Task 5: 병합 (편명 보조 매칭 + 조건부 최저가)
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(m2): flight-number secondary matching and conditional best price`
- 한 일: `domain/results.py` — `_group`(flight_key 1차 + (date, 공항, 편명) 2차 union-find, 편명 빈 견적 제외), 대표 leg=GF 최저(없으면 전체 최저), 제공자별 최저 1건으로 `prices`, `CondPrice`/`MergedLeg.best_cond`/`ProviderPrice.cond_*` 추가(신선 가격 중 cond 최저 < best_price일 때만). 테스트 5개 추가.
- 검증: `pytest tests/ -q` 174 passed, `python -m ruff check .` 통과.
- 다음 작업자에게: 대표 leg의 flight_key가 GF 키이므로 tracking 키는 GF 기준으로 안정. 표시 계층(Task 6+)에서 `best_cond` 사용.

## 2026-09-30 — Claude Code — M2 Task 6: 왕복 참고가 조건부·제공자 + API 뷰
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(m2): roundtrip reference per provider and conditional fields in API`
- 한 일: `RtReference`에 `rt_provider`/`cond_rt_min`/`cond_label` 추가(rt_min 낸 제공자, 동가면 이름 오름차순 첫째; cond는 신선 스냅샷 중 최저 cond_total_price가 rt_min보다 엄격히 낮을 때만). `api/views.py`에 `best_cond`, `prices[].cond_*`, `rt_reference[].rt_provider/cond_rt_min/cond_label` 추가(기존 키 유지). 테스트 4개 추가·test_trip_view_shape 키 갱신.
- 검증: `pytest tests/ -q` 178 passed, `python -m ruff check .` 통과.
- 다음 작업자에게: 프론트엔드가 새 키를 아직 사용하지 않음.

## 2026-09-30 — Claude Code — M2 Task 7: worker 다중 제공자 실행 + 제공자별 운영 알림
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(m2): run google flights and naver together, per-provider ops alerts`
- 한 일: `worker.py` — `ProviderSpec`, `execute_run/run_with_timeout(providers)`(제공자 호출 예외는 error 스냅샷으로 변환, run은 done), `main_loop`에 `httpx.AsyncClient` 추가·매 run마다 GF/Naver spec 구성, `evaluate_ops`를 제공자별(`ops:{name}` 쿨다운)·`list[str]` 반환으로 변경, 알림에 "카드 조건 시 N원 (라벨 등)" 추가. 테스트 갱신·추가.
- 검증: `pytest tests/ -q` 181 passed, `python -m ruff check .` 통과, `import flight_friend.worker` 성공.
- 다음 작업자에게: 기존 `ops` 알림 kind는 더 이상 쓰이지 않음(`ops:google_flights`로 대체 — 배포 직후 쿨다운이 새로 시작됨).

## 2026-09-30 — Claude Code — M2 Task 7 수정: 타임아웃 시 끝난 제공자 결과 보존
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `fix(m2): keep finished provider results when a run times out`
- 한 일: 제공자 호출을 개별 태스크로 실행, RUN_TIMEOUT 시 끝난 결과는 저장하고 미완료 호출은 취소 후 `error/"timeout"` 스냅샷으로 저장, run은 error·`run_with_timeout`은 True 유지. 호출 팩토리를 `_guarded` 내부에서 호출, main_loop finally에서 crawler/client close 독립 처리.
- 검증: `pytest tests/ -q` 182 passed, ruff 통과.

## 2026-09-30 — Claude Code — M2 Task 8: 화면 조건부 가격 표시, 상세 기본 펼침
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(m2-web): conditional prices, naver seller links, details open by default`
- 한 일: `types.ts`에 `CondPriceView`·`best_cond`·`cond_*`·`rt_provider/cond_rt_min/cond_label` 추가. `LegCard` 상세 기본 펼침 + 큰 토글(`상세 ▴/▾`), 가격 아래 `카드 조건 시 N원`, naver 링크 `판매사 선택 ↗`, 들여쓴 조건 줄. `SelectionBar` 카드 조건 합계 줄 + 왕복 참고에 제공자/조건가. (`providers.ts`는 이미 `naver` 표시명 있어 변경 없음)
- 검증(브라우저 확인, 헤드리스 Chromium 1200px/390px, 로컬 API + GF·Naver 시드): 상세 기본 펼침, 토글 높이 32px, 조건부 줄, GF `예약 ↗`/Naver `판매사 선택 ↗`/들여쓴 조건 행 링크, 선택 바 합계 줄(160,000원)과 왕복 참고(Naver · 카드 조건 시 300,000원), 두 폭 모두 가로 스크롤 없음. 조건 없는 편(B)은 조건 줄 없음.
- 검증(명령): `npm run build` 통과, `pytest tests/ -q` 182 passed, ruff 통과. 시드 데이터는 V2 테이블 truncate로 정리.
- 코드로만 확인(브라우저 미확인): `best_cond`가 best_price보다 비싼 경우 `min()` 처리, `cond_booking_url`이 null일 때 링크 생략, 한 편만 조건부일 때의 합계.
- 다음 작업자에게: 선택 바 왕복 참고 문구에 기존 "편도 합보다 …" 설명을 유지했다(브리프 문구에 덧붙임).

## 2026-09-30 — Claude Code — M2 최종 리뷰 수정 wave
- 브랜치 / 커밋: claude/dazzling-shannon-4x04v7 / fix(m2): alert links follow the cheapest provider; naver deadlines, mixed-airline RT, malformed itineraries
- 한 일: 알림 예약 링크를 최저가 제공자(best_provider의 fresh 항목) 링크로 변경. Naver `_post_search`에 asyncio.wait_for 전체 상한 추가(timeout → error "timeout"). `run_with_timeout` 반환값을 "google_flights 호출 시간 초과"로 한정해 Naver만 멈춘 경우 크롤러를 재생성하지 않음(run은 여전히 error). Naver 왕복 조합에서 가는편/오는편 첫 구간 항공사가 다르면 제외. 필수 필드가 없는 itinerary는 후보만 건너뜀. 테스트 추가(전이적 브릿지, 전부 Naver 대표 견적, 중복 flight_key 최저가, A01 없는 후보 제외 등).
- 검증: `python -m pytest tests/ -q -W error::RuntimeWarning` 192 passed, ruff, import, npm build.
- 결정 / 발견: 배포 직후 Naver의 낮은 A01 가격 때문에 Trip당 "추적 시작 이후 최저" 알림이 한 번 갈 수 있음(TODOS.md 배포 메모).
- 다음 작업자에게: 없음.

## 2026-09-30 — Claude Code — M2 Task 1: OCI 게이트 (사용자 결정으로 사후 확인으로 전환)
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `docs(m2): close OCI gate as post-deploy check`
- 한 일: 사용자 결정 — "이전 V1에서도 잘 됐으니 된다고 가정". 사전 확인(spike 스크립트 실행) 없이 게이트를 닫고, 확인을 배포 후 관측으로 옮김.
- 검증: 없음 (가정). 세션(미국 IP)에서는 새 provider로 실제 API 호출 성공 (ICN→FUK 74편).
- 다음 작업자에게: 배포 후 `/admin`에서 Naver 스냅샷이 `ok`인지 확인. `blocked`/`error`가 3회 이어지면 `ops:naver` 알림이 오고, 그때 브라우저 재시도(설계 D7)를 진행한다. 참고로 V1 Naver 수집은 2026-08-31부터 OCI에서 0건이었다(당시 원인 후보: 헤드리스 기본 UA — 새 provider는 데스크톱 UA로 직접 API 호출).

## 2026-09-30 — Claude Code — M2 배포 확인
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (master `6d579f5`에서 재시작) / `docs: M2 deployed, next-work order`
- 한 일: 사용자가 배포 후 `/admin`에서 GF·Naver 6개 스냅샷 모두 ✓ 확인(CTS #2, OIT #4 수동 run). TODOS에서 OCI 확인·배포 메모 제거, 진행 순서 기록.
- 다음 작업자에게: FE 대개편 brainstorming부터.

## 2026-09-30 — Claude Code — FE 대개편 설계 (brainstorming)
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `docs: FE redesign design`
- 한 일: 결정 — 전면 재설계(시각 > 정보 구조 > 모바일), shadcn/ui + 21st.dev·Mobbin 슬롯 교체, 제공자 배지 + 나란히 비교, Trip 상세 결정 우선 + 데스크톱 2단, 자잘한 변경 11개 전부, 메인 대시보드 카드 + 전체 다시 확인, 제자리 교체 + Vite 6·Tailwind v4, 모던 뉴트럴 테마(zinc+sky, Pretendard). 백엔드는 키 추가만(목록 API 필드, `POST /api/trips/refresh`, 조회 단위 스냅샷 저장·run 진행, next_auto_at, admin error).
- 다음 작업자에게: 사용자 설계 검토 후 writing-plans.
- FE 구현 계획 작성: 9 tasks (1–2 백엔드 API → 3 도구·shadcn·시드/스냅샷 스크립트 → 4 공용 컴포넌트·골격 → 5 대시보드 → 6 새 Trip → 7·8 Trip 상세 → 9 admin·정리).

## 2026-09-30 — Claude Code — FE 대개편 Task 1: 목록·상세 API 필드
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(fe-api): dashboard fields on trip list, next_auto_at`
- 한 일: `GET /api/trips` 항목에 best_combo, provider_totals, series, low, low_day, is_low_now, target_price, next_auto_at, provider_status, open_run_id 추가. `trip.next_auto_at`(상세)도 추가. 기존 키 유지.
- 검증: `pytest tests/ -q` 전체 통과, `python -m ruff check .` 통과.
- 결정 / 발견: `low`/`is_low_now`는 추적 일수가 MIN_TRACKING_DAYS 미만이면 null/False(기존 tracking_stats 동작). `series`는 기존 `_day_point` 형식(out_min/in_min 포함).
- 다음 작업자에게: Task 2(백엔드 refresh API) 진행.

## 2026-09-30 — Claude Code — FE 대개편 Task 2: 전체 다시 확인, 조회 단위 저장, admin 오류
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(fe-api): refresh-all endpoint, per-call snapshot saves, admin snapshot errors`
- 한 일: `POST /api/trips/refresh`(보관 Trip 제외, running/cooldown skip, 나머지 manual run 적재; `/api/trips/{trip_id}`보다 먼저 선언). worker `_execute`가 조회 task마다 끝나는 즉시 자기 observed_at으로 스냅샷 저장(타임아웃 시 남은 task만 error "timeout"). `recent_runs` 스냅샷에 `error`.
- 검증: `pytest tests/ -q -W error::RuntimeWarning` 201 passed, `python -m ruff check .` 통과.
- 결정 / 발견: 스냅샷 observed_at이 호출별로 달라져 `test_execute_run_saves_six_snapshots`의 "observed_at 1개" 단언 제거.
- 다음 작업자에게: Task 3 진행.

## 2026-09-30 — Claude Code — FE 대개편 Task 3: 도구 업그레이드·shadcn 초기화·검증 스크립트
- 브랜치 / 커밋: claude/dazzling-shannon-4x04v7 / `chore(fe): vite 6, tailwind v4, shadcn/ui base, seed and snapshot scripts`
- 한 일: Vite 6.4 + @vitejs/plugin-react 5.2(6.x는 vite 8 요구) + Tailwind 4.3 + @tailwindcss/vite. tailwind/postcss config 삭제, `apple-*` 토큰·그림자·radius를 `index.css`의 `@theme`로 이전(클래스 다크모드 `@custom-variant dark` 유지, v3 border 기본색 복원). shadcn CLI(React 18 유지, new-york/zinc, sky primary, `--provider-google_flights/naver`)로 컴포넌트 추가(+dialog는 calendar/command 의존). `@/` 별칭, `cn`. Pretendard CDN 링크. `scripts/dev_seed.py`, `scripts/ui_snap.py`.
- 검증: 브라우저 확인 — `npm run build` 통과, uvicorn+시드 후 `/ /trips/1 /trips/new /admin` 라이트·다크 1200/390 스크린샷으로 옛 화면 유지 확인, 390px 오버플로 없음. 코드만 — Pretendard 적용(샌드박스에서 CDN 미로드, 화면은 Roboto 폴백), sonner 테마 연동. pytest 201 passed, ruff 통과.
- 결정 / 발견: `sonner.tsx`는 next-themes `useTheme`를 쓰지만 Provider가 없어 항상 "system" — Toaster 사용 시 `.dark` 클래스 기준으로 고쳐야 함. `TooltipProvider`는 앱 루트에 감싸야 함. 번들 587kB(경고만).
- 다음 작업자에게: 개발 DB는 `python scripts/dev_seed.py --reset`로 재시드(a/b/c/d = trip 1~4). 스크린샷은 `.superpowers/`(gitignore).

## 2026-09-30 — Claude Code — FE 대개편 Task 4: 공용 컴포넌트와 앱 골격
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, `feat(fe): shared provider/price components and app shell`
- 한 일: `src/components/common/*`(ProviderBadge/PriceRow, CondPriceTag, StaleBadge, Money, Sparkline, EmptyState, ErrorState), `layout/AppShell`(상단 바 + TooltipProvider + Toaster), `providers.ts`→`src/lib/providers.ts`(PROVIDERS/providerMeta), ThemeToggle을 shadcn Button으로, App.tsx를 AppShell로 감쌈. Task 3 리뷰 반영: ui/*의 `cn`을 `@/lib/utils`로 통일, `cn`/`next-themes`/`autoprefixer`/`postcss` 제거, Toaster가 `.dark` 클래스 관찰, `dev_seed.py --reset`은 localhost/127.0.0.1 외 거부.
- 검증(브라우저): 시드 후 `ui_snap.py`로 `/ /trips/1 /trips/new /admin` 1200/390 라이트·다크 캡처 — 새 상단 바(제목, 새 여행, 관리, 테마 토글)와 다크 전환, 기존 페이지 동작 확인(홈 390, 상세 1200 다크, 관리 1200 열람).
- 검증(코드만): `npm run build` 통과, ruff 통과, pytest 201 passed. 신규 공용 컴포넌트(ProviderPriceRow 등)는 아직 어느 화면에서도 쓰이지 않아 렌더 미확인. `--reset` 원격 호스트 거부는 명령으로 확인.
- 다음 작업자에게: 공용 컴포넌트는 Task 5 이후 화면에서 사용. 기존 페이지는 아직 apple-* 스타일.

## 2026-09-30 — Claude Code — FE 대개편 Task 5: 메인 대시보드

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, `feat(fe): dashboard home with trip cards and refresh-all`
- 한 일: `pages/Dashboard.tsx`(자체 AppShell + `새 Trip`·`전체 다시 확인`, 3초 폴링, 지난 여행 Collapsible, Skeleton/Empty/Error), `components/dashboard/DashboardTripCard.tsx`(spec §4.2 1–7), `data/airports.ts`(`AIRPORTS`, `cityName`), `types.ts`/`api.ts`(`refreshAll`), `TripList.tsx` 삭제, App은 `/`만 Dashboard, 나머지 라우트는 로컬 Shell로 기존 유지. 다른 제공자 비교 줄은 `GF보다 N원 쌈`/`Naver보다`(짧은 라벨), CondPriceTag는 label=null(목록 API에 cond 라벨 없음).
- 검증(브라우저): 시드 4종 + `ui_snap.py /` 1200/390 라이트·다크 — 카드 a(7개 영역, `GF보다 4,000원 쌈`, 목표 달성), b(`GF보다` 줄 없음), c(`확인 중…` 스피너 — 시드에 열린 run 있음), 보관 d는 접힌 `지난 여행 (1)` 안, 가로 스크롤 없음. `전체 다시 확인` 클릭 시 토스트 `2개 확인 요청 · 1개 진행 중` 확인.
- 검증(코드만): `npm run build`, ruff, pytest 201 passed. `아직 확인 전`/`첫 확인 중…` 문구, `지금이 최저` 배지, CondPriceTag 긴 라벨 말줄임은 시드에 해당 상태가 없어 렌더 미확인(Task 7–8에서 실제 라벨로 확인).
- 다음 작업자에게: 390px에서 상단 바 `Flight Friend`가 두 줄로 접힘(AppShell, Task 4 소관). 상세·새 Trip 페이지는 아직 기존 스타일.
- (Task 5 fix round 1) 카드·스켈레톤 `rounded-2xl`, 추이 차트 카드 폭 전체·h-16(Sparkline에 `className` 옵션), 정렬(추적 중 먼저 → 미추적, 각 출발일순; 보관은 접힘), best_combo 없으면 `가격 확인 중`/`아직 확인 전` 텍스트, AppShell 제목 `whitespace-nowrap` + 390px에서 액션 아이콘만 표시, 문구 `새 Trip` 통일. 검증(브라우저): `ui_snap.py /` 라이트·다크 exit 0, OVERFLOW 출력 없음(390 포함), 스크린샷 확인. 검증(코드만): build, pytest 201, ruff.

## 2026-09-30 — Claude Code — FE 대개편 Task 6: 새 Trip과 공용 조건 입력

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, `feat(fe): new trip with range calendar, destination search, time sliders`
- 한 일: `components/inputs/{DateRangePicker,DestinationCombobox,TimeWindowSlider,AirlineChips}.tsx`, `components/trip/ConditionFields.tsx`(순수 props, Task 8 시트 재사용), `pages/NewTrip.tsx` 재작성(spec §5 순서, 640px 카드, 추적 Switch 기본 on, 만들기 → `/trips/{id}` + 토스트), `utils.ts`에 `minutesToHHMM/hhmmToMinutes/windowToSlider/sliderToWindow`(0–1440 ↔ null, 끝 1440 ↔ "23:59"). 추적 off로 만들면 생성 후 `patchTrip({tracking:false})`(POST에 tracking 필드 없음). 서버 422는 날짜 옆 문구로.
- 검증(브라우저): 시드 후 `ui_snap.py /trips/new` 1200/390 라이트·다크 확인, 390 콤보박스 목록("후쿠" → 후쿠오카 FUK)·캘린더 열림 스크린샷. Playwright: FUK 검색 선택 → 10.20·10.24 클릭(요약 `10.20(화) – 10.24(토) · 4박 5일`) → 가는 편 슬라이더 06:00–12:00 → 만들기 → `/trips/5`, `GET /api/trips/5`의 `prefs.out_dep_window == ["06:00","12:00"]`, `in_dep_window == null` 확인 후 Trip 5 삭제(DB).
- 검증(코드만): `npm run build`, ruff, pytest 201 passed. `직접 입력`(표에 없는 3글자 코드), AirlineChips, 상세 조건 Collapsible 펼침, 422 필드 문구, 추적 off 경로, 슬라이더 끝 1440 → "23:59"는 화면에서 확인하지 않음.
- 결정 / 발견: React 18에서 shadcn `Button`이 ref를 전달하지 않아 `PopoverTrigger asChild`(앵커 미설정)로 팝오버가 화면 밖(`translate(0,-200%)`)에 고정됨 → `ui/button.tsx`를 `forwardRef`로 수정. 번들 587→910kB(경고만).
- 다음 작업자에게: 다른 shadcn ui 컴포넌트를 `asChild` 트리거에 쓸 때도 React 18 ref 전달 확인. Trip 상세 시트(Task 8)는 `ConditionFields`를 그대로 사용.
- (Task 6 fix round 1) NewTrip: createTrip 성공 후엔 항상 `/trips/{id}`로 이동, 추적 끄기 PATCH 실패 시 에러 토스트만(중복 생성 방지). 필드 편집 시 해당 오류 지움. 검증(브라우저): 추적 OFF로 생성 → `GET /api/trips/{id}` `tracking == false`. 검증(코드만): PATCH 실패 분기(토스트+이동)는 try/catch 구조 확인만.

## 2026-09-30 — Claude Code — FE 개편 Task 7: Trip 상세 머리·지금 최선·진행 표시
- 브랜치 / 커밋: claude/dazzling-shannon-4x04v7 / `feat(fe): trip header, run progress, best-combo hero`
- 한 일: TripHeader, RunProgress(6칸 칩, 2초 폴링), BestComboHero(추적 요약·Sparkline 포함), CandidateChips, NearMissLine, TripSettingsSheet 추가. TripPage 재구성, `TripInfo.next_auto_at` 타입 추가. StatusHeader/TrackingSummary/Candidates/NearMissHint/TripSettings 삭제(Results에서 Candidates·NearMissHint 제거, 상단 jump 요청 prop 추가). dev_seed.py에 `--fake-run <trip_id>` 추가.
- 검증: 브라우저 확인 — ui_snap 1200/390 라이트·다크(trips 1,2,3), OVERFLOW 없음, 설정 시트, fake-run 진행 칩 중간/완료 캡처(shots/task-7). 코드만 확인 — 쿨다운(429) 표시, near-miss 문구(시드에 near_miss 없음), 후보 칩 스크롤 동작. `npm run build`, `ruff check .`, pytest 201 passed.
- 결정 / 발견: NearMissLine은 문구 생성을 위해 `legs` prop 추가. TripSettingsSheet는 open/onOpenChange prop 추가. RunProgress 제공자 목록 = trip.providers ∪ snapshot ∪ 알려진 제공자.
- 다음 작업자에게: Results 안에 FilterBar/LegList 구 스타일 유지(Task 8 교체). pytest는 dev DB를 비우니 이후 reseed 필요.

### 2026-09-30 — Claude Code — Task 7 리뷰 수정 1차
- 커밋: `fix(fe): trip hero tooltips, cond label, failed-run empty state`
- 한 일: 항공사 truncate에 title, 양 편 조건 라벨 동일 시 표시/다르면 `카드 조건 혼합`, 전 편 없음+providers 있음이면 "확인에 실패했어요", 폴링 실패 토스트 고정 id, providers.ts 미사용 헬퍼 삭제, 도시명 미매핑 시 코드 중복 제거, current==null이면 `확인가 없음`.
- 검증: 빌드 OK. 브라우저 — ui_snap /trips/1, /trips/3 1200/390 (shots/task-7/fix1), OVERFLOW 없음. 코드만 — 실패 빈 상태·혼합 라벨(시드에 해당 케이스 없음).

## 2026-09-30 — Claude Code — FE 대개편 Task 8: Trip 상세 항공편 목록·선택 패널·가격 추이
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, `feat(fe): leg tabs, selection panel, condition sheet, price history`
- 한 일: `LegCard` 재작성(슬롯, 기본 접힘, `상세 ▾/▴`, ProviderPriceRow·CondPriceTag·StaleBadge, 조건부 줄 말줄임+툴팁), `LegTabs`(가는/오는 편 탭, 가격순, `조건 밖 N개` Collapsible), `ConditionSheet`(요약 칩 → ConditionFields 시트 → patchTrip, seq·trip.id 가드), `SelectionPanel`(lg sticky / 모바일 하단 한 줄 바 `합계 · N박 ›` → 바텀 시트), `PriceHistoryChart`(Collapsible, 조합 최저 라인, 최저점, 목표가 기준선, 부분 데이터 속 빈 점). TripPage 2단(`lg:grid-cols-[1fr_360px]`). 삭제: LegList/FilterBar/SelectionBar/HistoryChart/Results, 고아 `isInvertedWindow`/`WINDOW_ORDER_MESSAGE`. `utils.nightsBetween` 추가.
- 이월 이슈: jump는 TripPage 한 곳에서 처리(effect 1회 스크롤 → 3초 뒤 null), LegTabs는 렌더 중 탭·조건 밖 펼침을 맞춤 → 재마운트 시 재생 없음. history 중복: Hero props 고정이라 `api.getHistory`에 같은 id 동시 요청 합치기(in-flight Map) 추가 → 상세 로드 시 `/history` 1회(브라우저 확인).
- 검증(브라우저): ui_snap `/trips/1 /trips/2 /trips/3` 1200/390 라이트·다크 exit 0, OVERFLOW 없음. Playwright(390): 하단 바 한 줄(390×56, 뷰포트 하단 고정), 긴 라벨 `현대 M2/M3 Edition2(이용실적 충족시)` 펼침 줄에서 말줄임(scrollW 225 > clientW 143) + hover 툴팁 표시, 바텀 시트 내용, Hero `↓`로 오는 편 탭 전환 + 스크롤 + amber 강조(390·1200, 반복 클릭도 재스크롤), 조건 시트에서 직항 저장 → 칩 `직항`, 탭 `가는 편 (5)`, `조건 밖 1개`(KE2201 경유), 토스트 `저장했어요`. 가격 추이 펼침 1200/390 라이트·다크. b(Naver 단독)는 배지 1개·왕복 참고 줄 없음.
- 검증(코드만): 조건 밖 편으로의 jump(시드에 near_miss 없음 — LegTabs가 Collapsible을 열도록 구현), stale 가격만 있는 편(“최신 가격 없음”, 선택 불가), 선택 없음 시 데스크톱 안내 문구/모바일 바 숨김, 저장 실패 문구.
- 결정 / 발견: Radix Tabs/Collapsible 내용은 Presence가 layout effect 뒤에 붙여 같은 커밋의 passive effect에선 DOM에 없음 → 스크롤을 rAF로 한 프레임 미룸. 탭 숫자는 조건 안 편 수. 옛 목록의 `출발시각` 정렬 토글·출국/귀국/조합 3계열 차트는 명세에 없어 뺌(가격순, 조합 최저 1계열).
- 다음 작업자에게: npm build, pytest 201 passed(이후 재시드). ui_snap 전체 페이지 캡처에서는 fixed 하단 바가 중간에 찍힘(캡처 특성).

## 2026-09-30 — Claude Code — FE 대개편 Task 9: /admin·마무리·정리
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, `feat(fe): admin redesign, remove legacy tokens and components`
- 한 일: `pages/Admin.tsx` 재작성 — 최근 실행(ProviderBadge + 상태 칩 `✓/차단 의심/결과 없음/오류`, 실패 칩 Radix 툴팁 + 네이티브 title에 `error`), 제공자별 일자 성공률(표 + 막대, 기간 7/14/30일), `<640px`는 표 대신 카드 목록(모바일은 툴팁이 탭으로 안 열리므로 오류 문구를 카드 안에 그대로 표시), Skeleton/ErrorState(다시 시도)/EmptyState. `types.ts` `AdminRunSnapshot.error`. `index.css`에서 `apple-*`·`--c-*`·`shadow-apple*`·`.tnum`·radius 덮어쓰기 제거, base를 shadcn 토큰(`--border`, `--background`/`--foreground`)으로, 폰트 스택 `-apple-system` → `system-ui`. `utils.formatDuration`(미사용) 삭제. 옛 컴포넌트는 Task 5–8에서 이미 모두 삭제돼 남은 것 없음.
- 이월 리뷰 항목: `api.getHistory` in-flight 공유를 `getTrip`/`patchTrip` 응답 시 해당 id 무효화(+ 늦게 끝난 옛 요청이 새 항목을 지우지 않게 identity 확인). 말줄임 요소에 네이티브 `title` 추가(LegCard 조건부 라벨, CondPriceTag, StaleBadge, DashboardTripCard 항공사·바닥줄, DestinationCombobox 공항명). SelectionPanel은 `pair`가 null이 되면 `sheetOpen=false`.
- 검증(브라우저): 재시드 후 `ui_snap.py` `/ /trips/new /trips/1 /trips/2 /trips/3 /admin` 1200/390 라이트·다크 exit 0, OVERFLOW 없음(shots/task-9). /admin 390 카드 목록·다크 확인, KIX #2 GF `출국 오류` 칩 hover 툴팁 `TimeoutError: page load`, title 문자열 확인. Playwright route로 /admin 로딩 Skeleton·500 ErrorState(`불러오지 못했습니다: boom` + 다시 시도)·빈 목록 EmptyState 캡처. body 배경/글자/카드 테두리 계산값이 라이트 `oklch(1 0 0)`/`oklch(0.141…)`/`oklch(0.92…)`, 다크 `oklch(0.141…)`/`oklch(0.985 0 0)`/`oklch(1 0 0 / 0.1)`로 shadcn 토큰을 따름.
- 검증(코드만): `차단 의심`·`결과 없음` 칩(시드에 blocked/empty 스냅샷 없음), getHistory 무효화, SelectionPanel 시트 리셋 — 동작은 화면에서 재현하지 않음. `rg "apple-" src` 0건, `npm run build`(500kB 청크 경고만 — recharts만 분리해도 515kB라 해결 안 됨), `python -m ruff check .`, pytest 201 passed(이후 재시드).
- 다음 작업자에게: 21st.dev 슬롯 교체는 TODOS에. `package.json`의 `@radix-ui/react-slot`·`date-fns`는 src에서 직접 import하지 않음(ui는 `radix-ui` 사용) — 정리 여부 판단 필요.

## 2026-09-30 — Claude Code — FE 대개편 최종 리뷰 수정
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`, `fix: dev_seed localhost guard for all modes`, `fix(fe): stale-only trips, stale window, view seq guards`, `perf(fe): lazy-load route pages to split the main bundle`
- 한 일: dev_seed 로컬 DB 가드를 모든 모드에 적용(flight_friend.db가 import 시점에 DATABASE_URL을 읽으므로 import 전에 검사, `::1` 허용, 탈출구 없음). API `trip_list_item.last_checked_at`(최신 스냅샷 시각, 키 추가만) + 테스트. 대시보드 카드: 확인 이력은 있으나 신선한 가격 없음 → `최신 가격 없음 · 다시 확인 필요`, 바닥줄은 `last_checked_at`, 실패 사유는 `STATUS_REASON` + 작은 빨간 글씨로 표시. BestComboHero: 모든 편 `best_price == null` → `최신 가격이 없어요`, 진짜 조건 불일치엔 `조건 시트 열기`(window 이벤트 `ff:open-condition-sheet`, Hero props 불변). StaleBadge는 `StaleWindowContext`(TripPage가 `window_minutes` 제공)로 신선도 기준을 받음 — LegCard 슬롯 props 불변. TripPage/Dashboard 응답 순서 가드(seq ref). `nextAutoLabel`(지났으면 `곧`, 다음 날이면 `내일 HH:MM`)을 utils로 통합. 라우트 페이지 `React.lazy` → 메인 청크 931kB → 315kB, 500kB 경고 사라짐.
- 검증(브라우저): 재시드 후 ui_snap `/ /trips/1 /trips/4 /admin` 1200/390 exit 0, OVERFLOW 없음(shots/final-fix). `/trips/4`(보관·stale) Hero `최신 가격이 없어요`. 대시보드 `지난 여행` 펼침 → (d) 카드 `최신 가격 없음 · 다시 확인 필요`, 바닥줄 `12일 전 확인`. KIX 카드에 `GF 오류` 표시(390에서 넘침 없음), `다음 자동 곧`. `/trips/4` 조건 밖 StaleBadge title `신선도 기준 2시간`(window 120분 반영). trip 1에 max_price 1000 임시 PATCH → `조건에 맞는 조합이 없어요` + `조건 시트 열기` 클릭 시 시트 열림, 이후 prefs 원복 확인.
- 검증(코드만): TripPage/Dashboard seq 가드(경합 재현 안 함), `내일 HH:MM` 분기(시드 next_auto_at이 같은 날), Suspense fallback 표시.
- 다음 작업자에게: pytest 202 passed, ruff OK, build OK. 시트 저장은 응답 시점에 seq를 받으므로 저장 요청 뒤·응답 전에 보낸 getTrip 결과는 버려짐(다음 재조회에서 회복).

## 2026-10-01 — Claude Code — Trip 삭제 기능
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (PR #65 머지 후 master에서 재시작) / `feat: delete trip`
- 한 일: `DELETE /api/trips/{id}` (204, 없으면 404) + `repo.delete_trip` (FK CASCADE로 run·snapshot·견적·알림 함께 삭제). 진행 중 run의 Trip이 지워지면 worker는 스택트레이스 대신 info 한 줄(`trip N deleted during run`)로 끝낸다. FE: 설정 시트 맨 아래 「Trip 삭제」 → 확인 Dialog(「이 여행을 삭제할까요?」) → 삭제 후 `/`로 이동 + 「삭제했어요」 토스트, 실패 시 오류 토스트·다이얼로그 유지. 보관된 Trip도 삭제 가능.
- 검증: pytest 204 passed (신규: 삭제 후 404·하위 테이블 0건·다른 Trip 보존, 없는 id 404, 실행 중 삭제 시 ERROR 로그 없음), `ruff check .` 통과, `npm run build` 통과. 브라우저(Chromium, 1200/390): 설정 시트·확인 다이얼로그 표시, 취소 시 닫힘, 삭제 후 `/` 이동·토스트, 대상 Trip API 404 — queued run이 있는 Trip(3)도 삭제됨.
- 결정 / 발견: 완전 삭제(보관 아님), 버튼은 설정 시트에만 (사용자 결정). shadcn alert-dialog 대신 기존 `Dialog` 사용(의존성 추가 없음).
- 다음 작업자에게: 다음은 Skyscanner 소스 — 데이터 접근 경로(웹 내부 API spike vs RapidAPI) 결정부터.

## 2026-10-01 — Claude Code — Skyscanner spike(보류) · V1 동결 리허설
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` (PR #66 머지 후 master에서 재시작) / `docs: skyscanner on hold, v1 freeze rehearsal`
- 한 일: Skyscanner 웹 접근 spike(throwaway, 저장소 미포함) — curl·Playwright headless/xvfb headful·홈페이지 워밍업·crawl4ai(`magic` 유무) 모두 홈페이지부터 PerimeterX 캡차. 사용자 결정으로 보류(TODOS에 근거·재개 조건). V1 동결 스크립트를 임시 DB `freeze_rehearsal`에서 리허설(V1 `d8e0422` `init_db` + V2 `init_schema` → `v1_freeze.sql` 2회).
- 검증: 리허설 결과 public에는 V2 6개(trips, search_runs, snapshots, leg_quotes, rt_quotes, alerts)만, v1에는 V1 테이블 9개 + `v_best_observed`. 2회차도 COMMIT(멱등). `v1.flight_legs` UPDATE → 트리거가 `v1.price_events`에 1행 기록(함수 `search_path=v1`). V2 `create_trip`·`enqueue_run`·`delete_trip` 정상. 코드·compose에 V1 테이블 참조 없음(grep). 임시 DB·worktree 삭제.
- 결정 / 발견: 캡차 풀이·가정용 프록시 우회는 하지 않는다.
- 다음 작업자에게: 서버에서 백업 → `v1_freeze.sql` 실행은 사용자가 한다(스크립트 머리말 명령). 그 다음 README·포트폴리오 재작성.

## 2026-10-01 — Claude Code — 저장소 정리 · README 재작성
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `docs: move docs into docs/, rewrite README for V2`
- 한 일: 루트 문서 `log.md`·`TODOS.md`·`ISSUES.md` → `docs/`, `readme.md` → `README.md`(V2 기준 전면 재작성, 스크린샷 3장 `docs/images/`), CLAUDE.md 포트폴리오 섹션 → `docs/PORTFOLIO.md`(V1 서술 그대로, 재작성 대기). AGENTS.md §3에 문서 위치 행 추가, 두 dockerignore를 `*.md`·`docs` 제외로 교체.
- 결정 / 발견: 루트 설정 파일(.dockerignore, .env.example, .gitignore, Caddyfile, Dockerfile, Dockerfile.collector(+.dockerignore), docker-compose.yml, requirements.txt, ruff.toml)은 모두 빌드·배포·CI에서 사용 중이라 유지. AGENTS.md·CLAUDE.md는 에이전트가 루트에서 읽으므로 유지. 과거 plan/spec 속 `log.md` 경로 표기는 기록이라 고치지 않음.
- 검증: pytest 204 passed, `ruff check .` 통과.
- 다음 작업자에게: `docs/PORTFOLIO.md`는 V1 기준 서술 — V2 기준 갱신 필요.

## 2026-10-01 — Claude Code — 공항 검색 전 세계 확장
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat(fe): worldwide airport search with korean names`
- 한 일: `scripts/gen_airports.py` 추가 — OurAirports(퍼블릭 도메인) 정기편·IATA 공항 4,133곳 → Naver `locationDetails` GraphQL(300개씩)로 한국어 도시·공항·국가명 → 매칭 2,392곳을 `flight_front/web/src/data/airports.json`(`[코드, 도시, 공항명, 국가, 도시 영문]`, 166KB/gzip 56KB)으로 생성·커밋. `data/airports.ts`는 수동 49개 목록 대신 JSON을 읽고 `POPULAR`(기존 목록 + CXR·PQC·DPS·CNX, ICN 제외)·`findAirport`·`searchAirports`(코드 일치 → 도시 시작 → 영문 도시 시작 → 포함, 상위 50) 제공. `DestinationCombobox`는 cmdk 자체 필터를 끄고 `searchAirports` 결과만 렌더, 빈 검색어면 「인기 여행지」. 서비스 설명 "일본 항공권" → "해외 항공권"(README·AGENTS·CLAUDE).
- 검증: 생성 스크립트 실제 실행(23초). 브라우저(1200/390): 빈 검색 인기 50개, "나트랑"·"nha"·"CXR" → 나트랑 캠란공항 CXR, "발리" → DPS, "로마"/"rome" → CIA·FCO, "zzz" → 「ZZZ 직접 입력」, 선택 후 라벨 "나트랑 (CXR)". CXR Trip 생성 → 상세 제목 "나트랑 CXR". pytest·ruff·build 통과(크기 경고 없음, 공항 데이터는 페이지 공용 청크).
- 결정 / 발견: 나트랑의 Naver 도시 코드는 `NHA`, 실제 공항은 `CXR`(캠란) — Trip은 공항 코드로 저장. Naver가 모르는 공항(약 1,700곳, 대부분 소규모 지방 공항)은 목록에서 제외(직접 입력은 가능). 별칭(호찌민/호치민)은 두지 않고 Naver 이름 + 영문 검색으로 대체.
- 다음 작업자에게: CXR 등 비일본 노선의 실제 GF·Naver 수집은 배포 후 확인 필요.

## 2026-10-02 — Claude Code — 가격 추이 차트를 수집(run) 단위로
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `feat: per-run price history chart`
- 한 일: `GET /api/trips/{id}/history/runs` 추가 — `run_values`를 그대로 직렬화(`run_id, at, combo, out_min, in_min, partial`), 진행 중(queued/running)인 최신 run은 일부 결과뿐이라 제외. 기존 `/history`(일 단위)·통계·알림·대시보드/Hero Sparkline은 그대로(사용자 결정 A). 상세 `PriceHistoryChart`는 새 엔드포인트 사용 — X축 실제 시각(로컬 자정 눈금), 직선 연결, 툴팁 `M/D HH:MM`, 최저점은 라벨 대신 캡션(`최저 209,800원 (10/1 13:08)`), 부분 데이터는 속 빈 점 유지. `dev_seed` (a)는 13~3일 전 하루 1회 + 최근 3일 6시간마다, 한 번은 Naver 가는 편 실패(부분).
- 확인: 2026-10-01 배포 후 사용자가 나트랑(CXR) Trip 수집 정상 확인 — 공항 확장(#68) 마무리.
- 검증: pytest 205 passed(신규: run 2개 → 점 2개·시각순·진행 중 run 제외, 없는 id 404), `ruff check .`, `npm run build`. 브라우저(1200/390, 390 다크): 시드 (a) 수집 22점(일 단위 14점), 날짜 눈금 중복 없음, 툴팁 시각 표시, 속 빈 점, 캡션 최저 표기, 가로 넘침 없음.
- 결정 / 발견: 처음엔 날짜 눈금 중복(`10/1 10/1`)과 우측 끝 "최저" 라벨 잘림, 곡선 보간이 관측 사이 값을 암시하는 문제가 있어 자정 눈금·캡션·직선으로 바꿈.

## 2026-10-02 — Claude Code — 에이전트 지시문 정리 (프롬프트 팁 적용)
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `docs: trim agent instructions`
- 한 일: 스킬 14→11 (`using-superpowers`·`writing-skills`·`dispatching-parallel-agents` 제거 — 미사용, `using-superpowers`는 "모든 응답 전 스킬 호출 강제"라 오호출 원인). CLAUDE.md: 없는 gstack 스킬 안내 삭제, "불명확하면 멈추고 물어라" → 사용자 결정 사항만 묻고 나머지는 가정을 밝히고 진행. AGENTS.md: §3 "물어본다" → 가장 가까운 레이어 + 보고, §9 끝난 V1 cron 메모 삭제, §10은 테스트가 못 잡는 금지만 남김, §11 작업 전 체크리스트 → 완료 기준(DoD). log.md: "작업 전 전부 읽어라" → 필요할 때 현재 상태·최신 항목만, 현재 상태 갱신.
- 검증: pytest 206 passed, `ruff check .` 통과. 제거한 스킬 참조는 벤더링 원본 2곳의 언급뿐(원본 비수정 원칙으로 유지).
- 결정 / 발견: `.claude/settings.local.json`(gitignore)에 은퇴한 V1 MCP 서버 토큰이 남아 있음 — 사용자가 서버 측 폐기 진행.

## 2026-10-02 — Claude Code — DB 커넥션 풀 · 스냅샷 로딩 경량화 · 대시보드 쿼리 묶기
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `perf: connection pool, tuple rows, batched dashboard queries`
- 측정 근거(변경 전 프로파일, 대시보드): dict 행 변환 41% · 병합 계산 24% · DB 접속 14%(쿼리마다 새 접속 ~7ms, 요청당 25회) · 쿼리 실행 9%.
- 한 일: `db.get_conn()`을 psycopg2 `ThreadedConnectionPool`(최대 10, 세마포어로 고갈 시 대기, 접속 옵션으로 시간대 지정, 끊긴 연결은 반납 안 함)로 교체 — 인터페이스 동일. `repo.load_snapshots`는 명시 컬럼 + 튜플 행으로 읽고(정렬에 `id` 동순위 기준 추가), `load_snapshots_for_trips`·`latest_runs`(DISTINCT ON) 추가. `views.trip_list`가 Trip 전체를 한 번에 읽어 `trip_list_item(trip, now, snaps, run)`에 넘기고, `trip_view`는 `latest_run` 2회 → 1회. 대시보드 쿼리 수: Trip 수 비례(8개 기준 ~33) → 고정 5.
- 검증: pytest 211 passed(신규: 풀 연결 재사용·시간대·오류 후 복구, 묶음 조회 = Trip별 조회, Trip별 최신 run), `ruff check .`. 고정 시드(Trip 8 × 120 run, 스냅샷 3,840·편도 견적 30,720)에서 이전 코드(master 워크트리)와 새 코드의 응답 25종(목록·상세·두 추이) 바이트 동일. 동시 120요청(40스레드) 전부 200.
- 결과(같은 데이터, TestClient 중앙값 2회): `/api/trips` 806 → 333ms(2.4배), `/api/trips/1` 111 → 39ms(2.9배), `/history/runs` 106 → 38ms. 테스트 스위트 14s → 6s.
- 다음 작업자에게: 남은 몫은 run별 병합(`run_values` → `current_legs`) 계산 — 도메인 로직이라 별도 작업으로.

## 2026-10-12 — Claude Code — 메인페이지 지연: 수집별 요약 캐시 · 응답 압축 · 폴링 겹침 방지
- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` / `perf: run summary cache, current-only quotes, compression`
- 진단: 운영(약 2주, Trip 6개)에서 `/api/trips` 서버 처리 약 4초, 상세 JSON 220~665KB 비압축, JS 315KB 비압축. 로컬 재현(Trip 6 × run 130, 편도 견적 31.2만 행)에서 5.8초 — 요청마다 이력 전체 견적을 읽고(~4.6초) 과거 run 792개를 매번 다시 병합(~4.4초, 프로파일러 기준). 이력에 비례해 계속 느려지는 구조. 확인 중엔 대시보드가 3초마다 폴링해 4초짜리 요청이 겹쳤다.
- 한 일:
  - `run_summaries` 테이블(끝난 run의 `RunValue` 캐시, run·trip CASCADE) + `flight_friend/history.py`: `run_values_for(_trips)`는 캐시를 쓰고 없거나 prefs_key·스냅샷 수가 다르면 그 run만 다시 계산·저장, 진행 중 run은 저장하지 않고 즉석 계산. `current_snapshots`는 스냅샷 행 전체 + 견적은 제공자·방향별 최신 ok 편도와 제공자별 최신 ok 왕복에만.
  - views(목록·상세·두 추이·run 진행)와 worker 알림이 history 사용, `run_view`는 견적 없이. worker 시작 시 요약 백필(멱등). `results._latest_ok` → `latest_ok`(공개). 쓰이지 않게 된 `repo.load_snapshots_for_trips` 제거.
  - Caddyfile `encode zstd gzip`, 대시보드 폴링을 `setInterval` → 응답 후 3초 `setTimeout` 연쇄.
  - `test_lifespan_creates_schema_when_tables_missing`의 DROP 목록에 `run_summaries` 추가 (CASCADE가 FK만 지워 이후 테스트가 격리를 잃던 문제).
- 검증: pytest 216 passed(신규 `test_history.py` 6: 전체 계산과 동일·캐시 저장, prefs 변경 재계산, 진행 중 run 미저장, 늦게 붙은 스냅샷 재계산, 현재 상태 동일, 묶음 = 개별), `ruff check .`, `npm run build`. 운영 규모 시드(+진행 중 run 1개)에서 master 워크트리와 새 코드의 응답 20종(목록·상세 6·추이 12·run 진행) 1.6MB 바이트 동일.
- 결과(같은 데이터, TestClient 중앙값 2회): `/api/trips` 6,060 → 126ms(48배), 상세 849 → 55ms, `/history/runs` 790 → 11ms, `/history` 780 → 10ms. 요약이 비어 있는 첫 요청은 7.3초(1회 백필, 배포 후엔 worker 시작 시 채움). gzip 추정: 상세 665KB → 33KB, JS 315KB → 102KB.
- 결정 / 발견: `test_worker`의 Trip 삭제 테스트가 남기는 "Task exception was never retrieved" 로그는 master에서도 동일(기존 minor). Caddy는 로컬에 없어 `encode` 설정은 배포 후 응답 헤더(`content-encoding`)로 확인 필요.
- 배포 후 확인(2026-10-12, 외부에서 curl, 서버 시간 = TTFB − TLS 연결): `/api/trips` 약 4.1초 → 약 0.37초(그중 `/healthz` 기준 왕복 ~0.23초), 상세 ~0.28초. `content-encoding: zstd` 적용 — 상세 JSON 388KB → 20KB, `/api/trips` 10.7KB → 1.8KB, JS 315KB → 107KB. 사용자 체감 "메인페이지 빨라짐".

## 2026-12-15 — Claude Code — 국내선 지원 (김포 출발 · Naver 국내선)

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7` — 설계 `35ffa71`, 계획 `dba7df3`, 구현 `396fb8c`(출발지) · `2a099ab`(호출 계획) · `0ffdd69`(Naver 국내선) · `9a06a18`(화면) + 시드·문서
- 계기: 제주 Trip에서 Naver가 매번 오류 — 국제선 API가 국내 공항끼리를 `400 All routes are domestic airports`로 거절. 출발지도 ICN 고정이라 제주 직항이 하루 1편 수준.
- 한 일:
  - Trip 출발 공항 선택(ICN·GMP, 기존 `trips.origin` 컬럼 사용 — 스키마 변경 없음). 목적지 ICN·GMP는 422.
  - `config.DOMESTIC_AIRPORTS`·`is_domestic`, `domain/schedule.planned_calls`(국내선이면 naver 왕복 제외) → worker와 run 응답 `calls`가 공유.
  - Naver 어댑터 국내선 분기: `flight/domestic/searchFlights`(limit 1000), 좌석 등급별 행을 항공편으로 묶어 최저 운임, 카드 할인(`discountFare`)은 더 쌀 때만 조건부, 코드셰어 제외, 링크는 날짜 검색 페이지.
  - 화면: 새 Trip 출발 토글(인천/김포), 목적지 목록에서 인천·김포 제외, "김포 출발" 표시(대시보드·상세·삭제 확인), 진행 칩은 `calls`대로.
  - `dev_seed.py`에 김포→제주 Trip(`seed_e`).
- 검증:
  - `pytest tests/ -q` → 247 passed + 1 deselected(`test_search_oneway_errors_when_crawl4ai_missing` — 로컬에 crawl4ai를 설치해서만 실패, CI 무관), `ruff check .` 통과, `npm run build` 통과.
  - `ui_snap.py` 1200/390px·다크: 가로 넘침 없음. 새 Trip 화면에서 김포 토글 `aria-pressed`, 목적지 검색 "김포/인천/GMP/ICN" 결과 0건, "제주" 정상.
  - 실측(로컬): Naver 국내선 GMP→CJU ok 106편, GMP→HND(국제선 경로) ok 75편, ICN→CJU 2027-01-14는 그날 운항 없음(0행, `empty` 정상).
  - 로컬 worker run 1회(김포→제주): `done`, 호출 5건. Naver 2건 ok. GF는 오는 편 ok·가는 편/왕복 `blocked` — 같은 시점 인천→후쿠오카도 `blocked`라 샌드박스 IP 차단(코드 무관). 오는 편 카드 108개 중 72개가 GF·Naver 병합.
- 결정 / 발견: 국내선 GF 왕복은 유지(오전 실측 ok 71건). 국내선 fixture는 실측 응답에서 앞 6개 항공편만, `fares[].etc`(판매처 내부 블롭)는 제거.
- 다음 작업자에게: 배포 후 OCI에서 김포→제주 Trip 첫 run의 Naver 국내선 상태 확인(로컬은 차단 없음, OCI 데이터센터 IP는 미확인 — 막히면 기존 blocked 판정·운영 알림이 잡는다).

## 2026-12-16 — Claude Code — worker 이미지 빌드 실패 수정 (libatomic1)

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`
- 계기: PR #73 머지 후 Deploy 실패. app은 정상 배포·헬스체크 통과, worker 이미지 빌드에서 `playwright install` 이 exit 127.
- 원인: `crawl4ai>=0.8.0` 미고정 → 이번 빌드에서 crawl4ai 0.9.6 / Playwright 1.66.0 설치. 1.66.0 번들 `driver/node`(arm64)가 `libatomic.so.1`을 새로 요구하는데 `python:3.11-slim`에 없음.
  arm64 휠을 받아 `readelf -d`로 비교: 1.66.0만 `NEEDED libatomic.so.1`, 1.64.1은 없음.
- 한 일: `Dockerfile.collector`에서 `playwright install` 전에 `apt-get install libatomic1` (같은 RUN, apt cache mount 그대로).
- 검증: 이 환경엔 Docker가 없어 이미지 빌드는 배포에서 확인. 패키지명은 같은 베이스 이미지의 10/29 빌드 로그(`trixie/main arm64 libatomic1`)로 확인.
- 발견: 10/29 배포 실패는 서버 디스크 부족(`no space left on device`)이었다 → 서버 worker는 그 이전 이미지로 동작 중이었음(국내선 코드 미반영).
- 다음 작업자에게: 배포 성공 전까지 김포 출발 Trip은 옛 worker가 인천 출발로 수집한다. 의존성 고정(crawl4ai/playwright)은 보류(사용자 결정).

## 2026-12-16 — Claude Code — 배포 디스크 부족 대응 + 서버 점검 워크플로

- 브랜치 / 커밋: `claude/dazzling-shannon-4x04v7`
- 계기: #74(libatomic1) 머지 후 재배포에서 Playwright 설치는 통과했지만 worker 이미지 압축 해제 중 `no space left on device` (10/29 실패와 같은 원인).
- 한 일:
  - `deploy.yml`: worker 빌드 직전에 `df -h /`·`docker system df`를 로그로 남기고, 여유가 10G 미만이면 `docker builder prune -af` + `docker image prune -f`. 볼륨·태그 이미지(:prev)는 대상 아님. 여유가 충분하면 캐시를 유지(캐시 없으면 worker 빌드 10분+).
  - `server-check.yml`(수동 실행): 배포와 같은 SSH 비밀값으로 디스크·Docker·컨테이너 상태 출력, `prune` 입력이 true면 같은 정리. 배포와 같은 concurrency 그룹으로 직렬화.
- 검증: YAML 파싱·`bash -n` 통과, 여유 공간 계산 스니펫 로컬 실행 확인. 실제 동작은 머지 후 Actions에서 확인.
- 다음 작업자에게: 서버에 "직접 쿼리" 수단은 아직 없음 — 사용자와 방식 논의 예정.
