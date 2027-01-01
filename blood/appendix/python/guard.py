"""규칙(appendix/01_규칙.md)의 파이썬판. 밖에서 온 값은 여기서 한 번 읽어 형이 정해진 값으로 바꾸고, 그 뒤로는 그 값만 쓴다."""
from __future__ import annotations

import json
import re
import sys
from collections.abc import Callable, Iterable
from dataclasses import dataclass
from datetime import datetime, timedelta, timezone
from enum import Enum
from typing import assert_never, cast

type Json = None | bool | int | float | str | list[Json] | dict[str, Json]
type Record = dict[str, Json]


class Bad(Exception):
    def __init__(self, code: str) -> None:
        super().__init__(code)
        self.code = code


def _unique(pairs: list[tuple[str, Json]]) -> Record:
    made = dict(pairs)
    if len(made) != len(pairs):
        raise Bad("duplicate_field")
    return made


def _constant(_: str) -> Json:
    raise Bad("bad_json")


def decode(line: bytes) -> Record:
    try:
        value = cast(Json, json.loads(line.decode("utf-8"), object_pairs_hook=_unique, parse_constant=_constant))
        json.dumps(value, ensure_ascii=False).encode()     # 짝 없는 서로게이트(\ud800)는 글이 아니다. 나중에 출력하다 죽는다
    except (ValueError, RecursionError):
        raise Bad("bad_json") from None
    if not isinstance(value, dict):
        raise Bad("bad_json")
    return value


def integer(value: Json, code: str) -> int:
    if not isinstance(value, int) or isinstance(value, bool) or not -(2**63) <= value < 2**63:
        raise Bad(code)
    return value


# --- custody ---------------------------------------------------------------------------------------

BLANK = " \t\r\n"
TIME = re.compile(r"(\d{4})-(\d\d)-(\d\d)T(\d\d):(\d\d):(\d\d)(?:\.\d+)?(?:Z|([+-])(\d\d):(\d\d))", re.ASCII)


def utc_time(value: Json) -> str:
    hit = TIME.fullmatch(value) if isinstance(value, str) else None
    if hit is None:
        raise Bad("bad_time")
    year, month, day, hour, minute, second = (int(hit[i]) for i in range(1, 7))
    off_hour, off_minute = int(hit[8] or 0), int(hit[9] or 0)
    if off_hour > 23 or off_minute > 59:
        raise Bad("bad_time")
    offset = timedelta(hours=off_hour, minutes=off_minute)
    try:
        wall = datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc)
        at = wall + offset if hit[7] == "-" else wall - offset
    except (ValueError, OverflowError):
        raise Bad("bad_time") from None
    return f"{at:%Y-%m-%dT%H:%M:%SZ}".zfill(20)


def text(value: Json, most: int) -> str:
    if not isinstance(value, str) or len(value) > most or not value.strip(BLANK):
        raise Bad("bad_text")
    if any(c < " " and c not in "\n\t" for c in value):
        raise Bad("bad_text")
    return value.strip(BLANK)


def optional_text(value: Json, most: int) -> str | None:
    if value is None or (isinstance(value, str) and not value.strip(BLANK)):
        return None
    return text(value, most)


CUSTODY = {"kind", "action", "target", "at", "handed_by", "received_by", "receipt_ref", "note"}


def custody(record: Record) -> Record:
    if set(record) - CUSTODY:
        raise Bad("unknown_field")
    action = record.get("action")
    if action not in ("acquired", "handed_over"):
        raise Bad("bad_action")
    out: Record = {
        "action": action,
        "target": text(record.get("target"), 300),
        "at": utc_time(record.get("at")),
        "handed_by": text(record.get("handed_by"), 200),
        "received_by": text(record.get("received_by"), 200),
    }
    for name, most in (("receipt_ref", 200), ("note", 2000)):
        value = optional_text(record.get(name), most)
        if value is not None:
            out[name] = value
    return out


# --- mail ------------------------------------------------------------------------------------------

def folder_items(value: Json) -> int | None:
    """폴더들의 항목 수. 하나라도 모르면 None이다. 모르는 것은 0이 아니다."""
    if value is None:
        return None
    if not isinstance(value, list):
        raise Bad("bad_folders")
    counts: list[int | None] = []
    for folder in value:
        if not isinstance(folder, dict):
            raise Bad("bad_folders")
        items = folder.get("FolderItems")
        if items is not None and not isinstance(items, list):
            raise Bad("bad_items")
        counts.append(None if items is None else len(items))
    known = [c for c in counts if c is not None]
    return sum(known) if known and len(known) == len(counts) else None


def mail(record: Record) -> Record:
    given = record.get("OperationCount")
    count = None if given is None else integer(given, "bad_count")
    if count is not None and count < 0:
        raise Bad("bad_count")
    items = folder_items(record.get("Folders"))
    if items is not None:
        return {"items": items, "basis": "folders"}
    return {"items": count, "basis": "unknown" if count is None else "operation_count"}


# --- absence ---------------------------------------------------------------------------------------

class Result(Enum):
    ABSENT = "absent"
    FOUND = "found"
    UNVERIFIABLE = "unverifiable"


@dataclass(frozen=True)
class Window:
    start: int
    end: int

    def __post_init__(self) -> None:
        if self.start >= self.end:
            raise Bad("bad_window")

    def overlaps(self, other: Window) -> bool:
        return self.start < other.end and other.start < self.end


@dataclass(frozen=True)
class Subject:
    """호스트와 계정은 늘 한 짝이다. account가 None이면 모든 계정이다."""
    host: str
    account: str | None

    def _same_host(self, other: Subject) -> bool:
        return fold(self.host) == fold(other.host)

    def includes(self, other: Subject) -> bool:
        if not self._same_host(other):
            return False
        return self.account is None or (other.account is not None and fold(self.account) == fold(other.account))

    def touches(self, other: Subject) -> bool:
        return self.includes(other) or other.includes(self)


@dataclass(frozen=True)
class Run:
    subject: Subject
    window: Window
    result: Result


def fold(name: str) -> str:
    return "".join(c.lower() if c.isascii() else c for c in name)


def _dict(value: Json) -> Record:
    if not isinstance(value, dict):
        raise Bad("bad_shape")
    return value


def _list(value: Json) -> list[Json]:
    if not isinstance(value, list):
        raise Bad("bad_shape")
    return value


def read_subject(value: Json) -> Subject:
    record = _dict(value)
    host, account = record.get("host"), record.get("account", False)
    if not isinstance(host, str) or not (account is None or isinstance(account, str)):
        raise Bad("bad_shape")
    return Subject(host, account)


def read_window(value: Json) -> Window:
    record = _dict(value)
    return Window(integer(record.get("from"), "bad_shape"), integer(record.get("to"), "bad_shape"))


def read_run(value: Json) -> Run:
    result = _dict(value).get("result")
    if not isinstance(result, str):
        raise Bad("bad_shape")
    try:
        return Run(read_subject(value), read_window(value), Result(result))
    except ValueError:
        raise Bad("bad_result") from None


def is_covered(subject: Subject, window: Window, runs: Iterable[Run]) -> bool:
    spans: list[Window] = []
    for run in runs:
        match run.result:
            case Result.ABSENT:
                if run.subject.includes(subject):
                    spans.append(run.window)
            case Result.FOUND:
                if run.subject.touches(subject) and run.window.overlaps(window):
                    return False
            case Result.UNVERIFIABLE:
                pass
            case _:
                assert_never(run.result)
    reached = window.start
    for span in sorted(spans, key=lambda s: s.start):
        if span.start > reached:
            break
        reached = max(reached, span.end)
    return reached >= window.end


def absence(record: Record) -> Record:
    claim = _dict(record.get("claim"))
    pairs = [read_subject(p) for p in _list(claim.get("pairs"))]
    window = read_window(claim)
    runs = [read_run(r) for r in _list(record.get("runs"))]
    if not pairs:
        raise Bad("no_pairs")
    uncovered: list[Json] = [{"host": p.host, "account": p.account} for p in pairs if not is_covered(p, window, runs)]
    return {"covered": not uncovered, "uncovered": uncovered}


# --- 줄 -------------------------------------------------------------------------------------------

KINDS: dict[str, Callable[[Record], Record]] = {"custody": custody, "mail": mail, "absence": absence}


def check_line(line: bytes) -> Record:
    try:
        record = decode(line)
        kind = record.get("kind")
        if not isinstance(kind, str) or kind not in KINDS:
            raise Bad("bad_kind")
        return {"ok": KINDS[kind](record)}
    except Bad as bad:
        return {"error": bad.code}


def check_all(data: bytes) -> list[Record]:
    out: list[Record] = []
    passed = failed = 0
    for number, line in enumerate(data.split(b"\n"), 1):
        if not line.strip():
            continue
        done = check_line(line)
        passed, failed = passed + ("ok" in done), failed + ("error" in done)
        out.append({"line": number, **done})
    out.append({"read": passed + failed, "ok": passed, "error": failed})
    return out


def main() -> None:
    for row in check_all(sys.stdin.buffer.read()):
        print(json.dumps(row, ensure_ascii=False, separators=(",", ":")))


if __name__ == "__main__":
    main()
