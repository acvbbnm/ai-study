"""규칙에서 바로 나온 예와 성질. Blood판(blood/guard/guard_tests.blood)과 같은 성질을 같은 횟수(200)로 쓴다."""
from __future__ import annotations

import json
from datetime import date, timedelta

from hypothesis import given, settings
from hypothesis import strategies as st

from guard import Json, Record, Run, Result, Subject, Window, check_all, check_line, is_covered

settings.register_profile("same", max_examples=200, deadline=None, derandomize=True)
settings.load_profile("same")


def check(record: Record) -> Record:
    return check_line(json.dumps(record).encode())


def custody(**changed: Json) -> Record:
    return {"kind": "custody", "action": "acquired", "target": "kape", "at": "2026-12-04T09:00:00+09:00",
            "handed_by": "a", "received_by": "b", **changed}


def folder(size: int | None) -> Json:
    items: list[Json] = [0] * (size or 0)
    return {"FolderItems": None if size is None else items}


# --- 예 --------------------------------------------------------------------------------------------

def test_custody_example() -> None:
    assert check(custody()) == {"ok": {"action": "acquired", "target": "kape", "at": "2026-12-04T00:00:00Z",
                                       "handed_by": "a", "received_by": "b"}}
    assert check(custody(at="2026-12-04T09:00:00")) == {"error": "bad_time"}
    assert check(custody(extra="x")) == {"error": "unknown_field"}


def test_mail_example() -> None:
    folders: list[Json] = [{"FolderItems": [1, 2]}, {"FolderItems": [3]}]
    assert check({"kind": "mail", "Folders": folders}) == {"ok": {"items": 3, "basis": "folders"}}
    assert check({"kind": "mail", "OperationCount": 4}) == {"ok": {"items": 4, "basis": "operation_count"}}
    assert check({"kind": "mail"}) == {"ok": {"items": None, "basis": "unknown"}}


def test_absence_example() -> None:
    run: Record = {"host": "ws01", "account": None, "from": 0, "to": 10, "result": "absent"}
    claim: Record = {"pairs": [{"host": "ws01", "account": "a"}], "from": 0, "to": 10}
    assert check({"kind": "absence", "claim": claim, "runs": [run]}) == {"ok": {"covered": True, "uncovered": []}}
    assert check({"kind": "absence", "claim": {**claim, "to": 11}, "runs": [run]}) == {
        "ok": {"covered": False, "uncovered": [{"host": "ws01", "account": "a"}]}}


# --- 성질 ------------------------------------------------------------------------------------------

@given(st.integers(1, 3000), st.integers(0, 13), st.integers(0, 32), st.integers(0, 26), st.integers(0, 61),
       st.integers(0, 61))
def test_time_passes_only_when_every_part_exists(y: int, mo: int, d: int, h: int, mi: int, s: int) -> None:
    try:
        date(y, mo, d)
        real = h < 24 and mi < 60 and s < 60
    except ValueError:
        real = False
    done = check(custody(at=f"{y:04}-{mo:02}-{d:02}T{h:02}:{mi:02}:{s:02}Z"))
    assert ("ok" in done) == real


@given(st.integers(0, 400), st.integers(-1439, 1439))
def test_offset_moves_the_time_back(days: int, offset: int) -> None:
    sign, size = ("-", -offset) if offset < 0 else ("+", offset)
    at = (date(2026, 1, 1) + timedelta(days=days)).isoformat() + f"T12:00:00{sign}{size // 60:02}:{size % 60:02}"
    minutes = days * 1440 + 720 - offset
    day, rest = divmod(minutes, 1440)
    want = (date(2026, 1, 1) + timedelta(days=day)).isoformat() + f"T{rest // 60:02}:{rest % 60:02}:00Z"
    done = check(custody(at=at))["ok"]
    assert isinstance(done, dict) and done["at"] == want


@given(st.integers(0, 320), st.sampled_from("a가🙂"))
def test_target_length_counts_characters(size: int, char: str) -> None:
    assert ("ok" in check(custody(target=char * size))) == (1 <= size <= 300)


@given(st.lists(st.one_of(st.none(), st.integers(0, 5)), max_size=5), st.one_of(st.none(), st.integers(0, 9)))
def test_an_unknown_folder_is_never_counted_as_zero(sizes: list[int | None], count: int | None) -> None:
    folders: list[Json] = [folder(n) for n in sizes]
    known = [n for n in sizes if n is not None]
    done = check({"kind": "mail", "Folders": folders, "OperationCount": count})
    if sizes and len(known) == len(sizes):
        assert done == {"ok": {"items": sum(known), "basis": "folders"}}
    else:
        assert done == {"ok": {"items": count, "basis": "unknown" if count is None else "operation_count"}}


@given(st.one_of(st.booleans(), st.text(max_size=3), st.floats(0, 9), st.integers(-9, -1)))
def test_a_count_that_is_not_a_count_is_refused(value: bool | str | float | int) -> None:
    assert check({"kind": "mail", "OperationCount": value}) == {"error": "bad_count"}


NAMES = st.sampled_from(["a", "b"])
SUBJECTS = st.builds(Subject, NAMES, st.one_of(st.none(), NAMES))
WINDOWS = st.tuples(st.integers(0, 6), st.integers(1, 6)).map(lambda w: Window(w[0], w[0] + w[1]))
RUNS = st.lists(st.builds(Run, SUBJECTS, WINDOWS, st.sampled_from(Result)), max_size=6)


@given(SUBJECTS, WINDOWS, RUNS)
def test_covered_means_every_moment_of_every_account_was_checked(who: Subject, window: Window, runs: list[Run]) -> None:
    """a, b와 이름을 모르는 계정(?)을 하나씩, 시각도 하나씩 짚어 보는 느린 정의와 견준다."""
    def hits(run: Run, account: str, t: int) -> bool:
        return (run.subject.host == who.host and run.subject.account in (None, account)
                and run.window.start <= t < run.window.end)

    accounts = ["a", "b", "?"] if who.account is None else [who.account]
    cells = [(a, t) for a in accounts for t in range(window.start, window.end)]
    want = all(any(hits(r, a, t) and r.result is Result.ABSENT for r in runs)
               and not any(hits(r, a, t) and r.result is Result.FOUND for r in runs) for a, t in cells)
    assert is_covered(who, window, runs) == want


@given(st.lists(st.sampled_from(["", "{}", "x", '{"kind":"mail"}', '{"kind":"mail","OperationCount":-1}']), max_size=8))
def test_no_line_disappears(lines: list[str]) -> None:
    out = check_all("\n".join(lines).encode())
    wrote = [number for number, line in enumerate(lines, 1) if line]
    assert [row["line"] for row in out[:-1]] == wrote
    passed = sum(line == '{"kind":"mail"}' for line in lines)
    assert out[-1] == {"read": len(wrote), "ok": passed, "error": len(wrote) - passed}


@given(st.sampled_from(["kind", "at", "note"]))
def test_a_repeated_name_is_refused(name: str) -> None:
    line = json.dumps(custody(note="n"))[:-1] + f', "{name}": "2026-12-04T00:00:00Z"}}'
    assert check_line(line.encode()) == {"error": "duplicate_field"}
