# tests/test_naver_domestic.py — Naver 국내선 검색 (김포→제주 2027-01-13 실측 응답을 줄인 fixture)

import asyncio
import json
import os
from datetime import date

import httpx
import pytest

from flight_friend.providers.naver import (
    API_URL,
    DOMESTIC_API_URL,
    build_domestic_search_url,
    search_oneway,
)

pytestmark = pytest.mark.no_db

_FIXTURE = os.path.join(os.path.dirname(__file__), "fixtures", "naver_domestic_gmp_cju.sse")
_DATE = date(2027, 1, 13)
_URL = "https://flight.naver.com/flights/domestic/GMP-CJU-20270113?adult=1&fareType=YC"


def _snapshot() -> dict:
    with open(_FIXTURE, encoding="utf-8") as f:
        return json.loads(f.read().strip().removeprefix("data:"))


def _sse(snapshot: dict) -> httpx.Response:
    body = "data:" + json.dumps(snapshot, ensure_ascii=False) + "\n\n"
    return httpx.Response(201, headers={"content-type": "text/event-stream"}, content=body.encode())


def _run(handler, dep="GMP", arr="CJU"):
    async def go():
        async with httpx.AsyncClient(transport=httpx.MockTransport(handler)) as c:
            return await search_oneway(c, dep, arr, _DATE)

    return asyncio.run(go())


def _from(snapshot: dict):
    return _run(lambda req: _sse(snapshot))


def _flights(snapshot: dict, airline: str, number: str) -> list[dict]:
    return [
        f for f in snapshot["flights"]
        if f["segment"]["airlineCode"] == airline and f["segment"]["flightNumber"] == number
    ]


def _leg(result, numbers):
    return next(leg for leg in result.legs if leg.flight_numbers == numbers)


def _captured_request(dep: str, arr: str) -> httpx.Request:
    seen: list[httpx.Request] = []

    def handler(req: httpx.Request) -> httpx.Response:
        seen.append(req)
        return _sse(_snapshot())

    _run(handler, dep, arr)
    return seen[0]


def test_domestic_parses_and_groups_seat_classes():
    r = _from(_snapshot())
    assert r.status == "ok" and r.error is None
    assert [(leg.flight_numbers, leg.price) for leg in r.legs] == [
        (["WE 6501"], 33100), (["RS 6347"], 35300), (["TW 701"], 38000),
        (["LJ 6301"], 40200), (["KE 1003"], 42800),
    ]  # KE 5153(진에어 운항 코드셰어) 제외, 가격순


def test_domestic_leg_fields():
    leg = _leg(_from(_snapshot()), ["RS 6347"])
    assert leg.flight_key == "2027-01-13|GMP|CJU|06:00|07:15|0|RS"
    assert (leg.airline_iata, leg.airline_name) == ("RS", "에어서울")
    assert (leg.dep_airport, leg.arr_airport) == ("GMP", "CJU")
    assert (leg.dep_time, leg.arr_time, leg.duration_min, leg.stops) == ("06:00", "07:15", 75, 0)
    assert leg.booking_url == leg.search_url == build_domestic_search_url("GMP", "CJU", _DATE) == _URL
    assert (leg.cond_price, leg.cond_label, leg.cond_booking_url) == (33700, "KB국민 체크카드", _URL)


def test_domestic_cond_only_when_cheaper_and_null_discount_ignored():
    snap = _snapshot()
    rows = _flights(snap, "RS", "6347")
    for row in rows:
        for fare in row["fares"]:
            fare["discountFare"] = None
    fare = rows[0]["fares"][0]
    fare["discountFare"] = {
        "adultDiscountFare": 35300,  # 무조건 최저가와 같음 → 조건부 아님
        "discountInfo": {"cardType": {"code": "B86", "name": "KB국민 체크카드"}},
    }
    leg = _leg(_from(snap), ["RS 6347"])
    assert leg.price == 35300 and leg.cond_price is None and leg.cond_label is None
    assert leg.cond_booking_url is None


def test_domestic_drops_airport_mismatch_and_bad_time():
    snap = _snapshot()
    for row in _flights(snap, "RS", "6347"):
        row["segment"]["arrival"]["airportCode"] = "PUS"
    for row in _flights(snap, "LJ", "6301"):
        row["segment"]["departure"]["time"] = "605"
    numbers = [leg.flight_numbers for leg in _from(snap).legs]
    assert ["RS 6347"] not in numbers and ["LJ 6301"] not in numbers and ["WE 6501"] in numbers


def test_domestic_malformed_row_skipped_not_fatal():
    snap = _snapshot()
    snap["flights"].insert(0, {"segment": None, "fares": None})
    snap["flights"].insert(0, "junk")
    assert len(_from(snap).legs) == 5


def test_domestic_empty_flights_is_empty():
    snap = _snapshot()
    snap["flights"] = []
    r = _from(snap)
    assert r.status == "empty" and r.legs == []


def test_domestic_partner_note_when_incomplete():
    snap = _snapshot()
    snap["status"]["isComplete"] = False
    snap["status"]["completePartnerCount"] = 5
    r = _from(snap)
    assert r.status == "ok" and r.error == "partners 5/14"


def test_domestic_request_url_and_body():
    req = _captured_request("GMP", "CJU")
    assert req.method == "POST" and str(req.url) == DOMESTIC_API_URL
    body = json.loads(req.content)
    assert body["type"] == "domestic" and body["fareType"] == "YC" and body["tripType"] == "OW"
    assert body["itineraries"] == [
        {"departureAirport": "GMP", "arrivalAirport": "CJU", "departureDate": "20270113"}
    ]
    assert body["person"] == {"adult": 1, "child": 0, "infant": 0}
    assert body["flightFilter"]["limit"] == 1000
    assert body["flightFilter"]["filter"] == {"type": "departure"}
    assert req.headers["referer"] == "https://flight.naver.com/"


@pytest.mark.parametrize(
    "dep,arr,url",
    [
        ("ICN", "CJU", DOMESTIC_API_URL),  # 인천 출발 국내선
        ("GMP", "HND", API_URL),  # 김포 출발 국제선
        ("ICN", "FUK", API_URL),
    ],
)
def test_branch_by_route(dep, arr, url):
    assert str(_captured_request(dep, arr).url) == url


@pytest.mark.parametrize("code,status", [(403, "blocked"), (429, "blocked"), (500, "error")])
def test_domestic_http_status(code, status):
    r = _run(lambda req: httpx.Response(code))
    assert r.status == status and r.legs == []


def test_domestic_non_sse_is_blocked():
    r = _run(lambda req: httpx.Response(200, text="<html>captcha</html>"))
    assert r.status == "blocked"

