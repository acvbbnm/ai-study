"""되살린 오류(R1~R14)를 B와 C에 하나씩 심고 어느 단계에서 잡히는지 본다. 쓰기: mutants.py 결과.json
note가 '기본이 막음'이면 쓰던 표준 도구가 그 오류를 막고 있어서, 그것을 빼고 새로 짜야 심을 수 있었다는 뜻이다."""
import concurrent.futures as cf, difflib, json, pathlib, shutil, subprocess, sys, tempfile
root = pathlib.Path(__file__).resolve().parents[1]
D = "기본이 막음"
P = {
 "R1": (D, [("wall = datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc)",
             "if not 1 <= day <= 31:\n            raise Bad(\"bad_time\")\n        wall = datetime(year, month, 1, hour, minute, second, tzinfo=timezone.utc) + timedelta(days=day - 1)")]),
 "R2": (D, [("wall = datetime(year, month, day, hour, minute, second, tzinfo=timezone.utc)",
             "wall = datetime(year, month, day, 0, minute, second, tzinfo=timezone.utc) + timedelta(hours=hour)")]),
 "R3": ("", [("None if items is None else len(items)", "0 if items is None else len(items)")]),
 "R4": ("", [("    if not isinstance(value, int) or isinstance(value, bool)", "    if isinstance(value, str) and value.isdecimal():\n        value = int(value)\n    if not isinstance(value, int) or isinstance(value, bool)")]),
 "R5": ("", [("object_pairs_hook=_unique, ", ""), ("def _unique(pairs: list[tuple[str, Json]]) -> Record:\n    made = dict(pairs)\n    if len(made) != len(pairs):\n        raise Bad(\"duplicate_field\")\n    return made\n\n\n", "")]),
 "R6": ("", [("if run.subject.includes(subject):", "if any(fold(r.subject.host) == fold(subject.host) for r in seen) and any(\n                        r.subject.account is None or (subject.account is not None and fold(r.subject.account) == fold(subject.account))\n                        for r in seen):"),
             ("    spans: list[Window] = []\n", "    spans: list[Window] = []\n    runs = list(runs)\n    seen = [r for r in runs if r.result is Result.ABSENT]\n")]),
 "R7": ("", [("    return reached >= window.end", "    return reached >= window.end or any(s.overlaps(window) for s in spans)")]),
 "R8": ("", [("len(value) > most", "len(value.encode()) > most")]),
 "R9": ("", [("    if count is not None and count < 0:\n        raise Bad(\"bad_count\")\n", "")]),
 "R10": ("", [("(?:Z|([+-])(\\d\\d):(\\d\\d))\"", "(?:Z|([+-])(\\d\\d):(\\d\\d))?\"")]),
 "R11": ("", [("except (ValueError, OverflowError):", "except ValueError:")]),
 "R12": ("", [("        passed, failed =", "        if done.get(\"error\") == \"bad_json\":\n            continue\n        passed, failed =")]),
 "R13": ("", [("if run.subject.touches(subject) and run.window.overlaps(window):\n                    return False", "pass")]),
 "R14": ("", [("    UNVERIFIABLE = \"unverifiable\"\n", "    UNVERIFIABLE = \"unverifiable\"\n    PARTIAL = \"partial\"\n")]),
}
B = {
 "R1": (D, [("std.time.date(year.to_i32(), month, day) catch", "std.time.date(year.to_i32(), month, 1) catch"),
            ("let days = std.time.days_from_civil(date)", "let days = std.time.days_from_civil(date) + day.to_i64() - 1")]),
 "R2": (D, [("let .Some(hour) = std.time.Hour.check(digits(s, 11, 2)?.to_u8()) else { fail .Time }", "let hour = digits(s, 11, 2)?")]),
 "R3": ("", [(".None => return .None\n        }\n    }\n    .Some(sum)", ".None => {}\n        }\n    }\n    .Some(sum)")]),
 "R4": (D, [("count: Option<u64>,\n}\n", "count: Option<std.json.Value>,\n}\n\nfn loose(v: Option<std.json.Value>) -> Option<u64> fails { Bad } {\n    let .Some(x) = v else { return .None }\n    if x is .Null { return .None }\n    if x is .Str(s) { return .Some(std.num.parse_u64(s) catch { _ => fail .Count }) }\n    let .Some(n) = x.as_u64() else { fail .Count }\n    .Some(n)\n}\n"),
            ("pub fn count_mail(m: MailIn) -> Mail {", "pub fn count_mail(m: MailIn) -> Mail fails { Bad } {"), ("m.count) {", "loose(m.count)?) {"), ("    count_mail(m)\n", "    count_mail(m)?\n")]),
 "R5": (D, [("    if repeats(v) { fail .Duplicate }\n", "    let line = std.bytes.of_str(last_wins(v))\n"),
            ("/// 어느 깊이에서든 한 객체에 같은 이름이 두 번 있는가.\nfn repeats", "fn last_wins(v: std.json.Value) -> str {\n    let .Object { keys, values } = v else { return v.encode() }\n    let parts: Vec<str> = []\n    for i in 0..keys.len() {\n        let later = false\n        for j in i + 1..keys.len() { if keys[j] == keys[i] { later = true } }\n        if !later { parts.push(\"${std.json.encode(keys[i])}:${values[i].encode()}\") }\n    }\n    \"{${std.text.join(parts, \",\")}}\"\n}\n\nfn repeats")]),
 "R6": ("", [(".Absent => if run.subject.includes(who)", ".Absent => if host_seen && account_seen"),
             ("    let spans: Vec<(i64, i64)> = []\n", "    let spans: Vec<(i64, i64)> = []\n    let host_seen = false\n    let account_seen = false\n    for r in runs {\n        if r.result is .Absent {\n            if same(r.subject.host, who.host) { host_seen = true }\n            match (r.subject.account, who.account) {\n                (.None, _) => account_seen = true\n                (.Some(a), .Some(b)) => if same(a, b) { account_seen = true }\n                (.Some(_), .None) => {}\n            }\n        }\n    }\n")]),
 "R7": ("", [("    let reached = window.start\n", "    for s in spans { if s.0 < window.end && window.start < s.1 { return true } }\n    let reached = window.start\n")]),
 "R8": ("", [("length(s) > most", "s.len() > most")]),
 "R9": (D, [("@std.Json(rename: \"OperationCount\") count: Option<u64>", "@std.Json(rename: \"OperationCount\") count: Option<i64>"),
            ("pub struct Mail { items: Option<u64>", "pub struct Mail { items: Option<i64>"), ("items: .Some(n), basis: .Folders", "items: .Some(n.to_i64()), basis: .Folders")]),
 "R10": ("", [("        if at >= s.len() || (s.byte(at)", "        if at == s.len() { at -= 6; return utc_time(\"${s}Z\")? }\n        if at >= s.len() || (s.byte(at)")]),
 "R11": ("", [("    if days < FIRST_DAY || days > LAST_DAY { fail .Time }\n", "")]),
 "R12": ("", [(".Err(bad) => { failed += 1;", ".Err(bad) => if bad is .Json {} else { failed += 1;")]),
 "R13": ("", [("if run.subject.touches(who) && run.window.overlaps(window) { return false }", "{}")]),
 "R14": ("", [("Absent, Found, Unverifiable }", "Absent, Found, Unverifiable, Partial }")]),
}
V = str(pathlib.Path(sys.executable).parent)
def run(cmd, cwd):
    r = subprocess.run(cmd, cwd=cwd, capture_output=True, text=True, timeout=170); return r.returncode, (r.stdout + r.stderr)[-1500:]
def one(job):
    arm, key = job
    note, edits = (P if arm == "B" else B)[key]
    src, name = (root / "python", "guard.py") if arm == "B" else (root / "blood/guard", "main.blood")
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / "guard"; shutil.copytree(src, d, ignore=shutil.ignore_patterns("__pycache__", ".hypothesis"))
        old = new = (d / name).read_text()
        for a, b in edits:
            assert new.count(a) == 1, (arm, key, a, new.count(a)); new = new.replace(a, b)
        (d / name).write_text(new)
        lines = sum(x[0] in "+-" and x[:3] not in ("+++", "---") for x in difflib.unified_diff(old.splitlines(), new.splitlines(), lineterm=""))
        static, said = run([V + "/pyright"], d) if arm == "B" else run(["blood", "check", "--all-errors"], d)
        row = {"id": key, "arm": arm, "note": note, "changed_lines": lines, "static": static != 0}
        if static: row["said"] = said
        else:
            t, said = run([V + "/python", "-m", "pytest"], d) if arm == "B" else run(["blood", "test"], d)
            row |= {"tests": t != 0, "said": said if t else ""}
        row["stage"] = "실행 전" if static else "시험" if row["tests"] else "못 잡음"
        return row
only = sys.argv[2:]                            # 번호를 주면 그것만 다시 하고 나머지는 전 결과를 둔다
jobs = [(a, k) for k in P for a in "BC" if not only or k in only]
with cf.ThreadPoolExecutor(4) as ex: rows = list(ex.map(one, jobs))
if only:
    fresh = {(r["arm"], r["id"]): r for r in rows}
    rows = [fresh.get((r["arm"], r["id"]), r) for r in json.loads(pathlib.Path(sys.argv[1]).read_text())]
pathlib.Path(sys.argv[1]).write_text(json.dumps(rows, ensure_ascii=False, indent=1))
for b, c in zip(rows[::2], rows[1::2]): print(b["id"], *(f'{r["arm"]}:{r["stage"]}{"("+r["note"]+")" if r["note"] else ""} {r["changed_lines"]}줄' for r in (b, c)), sep="\t")
