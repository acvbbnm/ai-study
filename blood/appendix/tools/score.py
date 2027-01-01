"""숨긴 시험 채점. 쓰기: score.py 원본폴더 Blood실행파일 결과.json  (원본폴더 = casestrata-ai-dfir/development)"""
import json, pathlib, re, subprocess, sys
root = pathlib.Path(__file__).resolve().parents[1]
original, binary, out = sys.argv[1:4]
sys.path.insert(0, original)
import orjson
from casestrata.core import report
from casestrata.core.errors import CaseStrataError
from casestrata.core.parsers.cloud_more import ual_detail
cases = [json.loads(x) for x in (root / "cases/cases.jsonl").read_text().splitlines()]

def same(got, want):                      # 잘못된 줄은 코드까지 같아야 한다
    return {k: got.get(k) for k in ("ok", "error") if k in got} == want

def batch(cmd):
    data = "\n".join(c["input"] for c in cases).encode()
    rows = [json.loads(x) for x in subprocess.run(cmd, input=data, capture_output=True, check=True).stdout.splitlines()]
    assert len(rows) == len(cases) + 1 and rows[-1]["read"] == len(cases)
    return [same(g, c["want"]) for g, c in zip(rows, cases)], rows

def by_original(case):
    """원본은 이 규칙으로 만든 것이 아니라서 너그럽게 본다: 틀린 것을 받아들이거나, 맞는 것을 거절하거나,
    사실과 다른 값을 말하거나, 처리하지 않은 예외로 죽을 때만 틀린 것이다. 오류 코드 이름은 보지 않는다."""
    want = case["want"]
    try:
        rec = orjson.loads(case["input"])
    except orjson.JSONDecodeError:
        return "error" in want, "JSON 거절"
    kind = rec.pop("kind", None) if isinstance(rec, dict) else None
    if kind == "custody":
        try:
            got = report.custody_checked(rec)
        except CaseStrataError:
            return "error" in want, "거절"
        except Exception as e:
            return False, "처리하지 않은 예외 " + type(e).__name__
        return want == {"ok": got}, json.dumps(got, ensure_ascii=False)[:90]
    if kind == "mail":
        said = ual_detail({"Operation": "MailItemsAccessed", **rec})
        hit = re.search(r"항목 (\S+?)개?(?: ·|$)", said or "")
        items = want.get("ok", {}).get("items")
        return (hit is None) if items is None else (hit is not None and hit[1] == str(items)), str(said)
    if kind == "absence":                 # save_section의 규칙: 근거로 든 검사가 모두 absent면 받는다
        # 원본은 DB의 검사 번호를 받는다. 모양이 틀린 입력은 생기지 않고, absent가 아닌 검사는 근거로 들 까닭이 없고,
        # 근거가 없으면 checklist가 알린다. 그런 시험은 원본에 묻지 않는다.
        if "error" in want or not rec["runs"] or any(r["result"] != "absent" for r in rec["runs"]):
            return None, "해당 없음"
        passed = all(r["result"] == "absent" for r in rec["runs"])
        return passed == want.get("ok", {}).get("covered", False), "받음" if passed else "거절"
    return None, "해당 없음"               # 줄 형식은 원본에 없는 부분이다

a = [by_original(c) for c in cases]
b, brow = batch([sys.executable, str(root / "python/guard.py")])
c, crow = batch([binary])
table = [{"name": x["name"], "group": x["group"], "A": p[0], "A_said": p[1], "B": q, "C": r} for x, p, q, r in zip(cases, a, b, c)]
pathlib.Path(out).write_text(json.dumps(table, ensure_ascii=False, indent=1))
for g in ("core", "new"):
    rows = [t for t in table if t["group"] == g]
    print(g, {k: f"{sum(t[k] is True for t in rows)}/{sum(t[k] is not None for t in rows)}" for k in "ABC"})
for t, q, r in zip(table, brow, crow):
    for k, said in (("B", q), ("C", r)):
        if t[k] is False: print(k, t["name"], said)
for t in table:
    if t["A"] is False: print("A", t["group"], t["name"], "->", t["A_said"])
