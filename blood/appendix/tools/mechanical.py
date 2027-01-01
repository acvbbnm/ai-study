"""기계가 만든 오류. 쓰기: mechanical.py B|C 결과.json   비교, 논리, 정수, 부울을 하나씩 바꾼다(씨앗 1, 최대 60개)."""
import concurrent.futures as cf, json, pathlib, random, re, shutil, subprocess, sys, tempfile
root = pathlib.Path(__file__).resolve().parents[1]; arm, out = sys.argv[1:3]; V = str(pathlib.Path(sys.executable).parent)
src, name, comment = (root / "python", "guard.py", "#") if arm == "B" else (root / "blood/guard", "main.blood", "//")
text = (src / name).read_text()
swap = {"<": "<=", "<=": "<", ">": ">=", ">=": ">", "==": "!=", "!=": "==", "and": "or", "or": "and", "&&": "||", "||": "&&",
        "True": "False", "False": "True", "true": "false", "false": "true"}
token = re.compile(r'(?<= )(<=|>=|==|!=|<|>|&&|\|\||and|or)(?= )|\b(True|False|true|false|\d+)\b')
spots, at, doc = [], 0, False
for line in text.splitlines(True):
    masked = re.sub(r'r?"(?:\\.|[^"\\])*"|\'(?:\\.|[^\'\\])*\'', lambda m: "\x01" * len(m[0]), line.split(comment)[0])
    if '"""' not in line:
        for m in token.finditer(masked): spots.append((at + m.start(), at + m.end(), swap.get(m[0]) or str(int(m[0]) + 1)))
    at += len(line)
random.Random(1).shuffle(spots); total = len(spots); spots = sorted(spots[:60])
def go(cmd, d): return subprocess.run(cmd, cwd=d, capture_output=True, text=True, timeout=60).returncode
def one(s):
    a, b, new = s
    with tempfile.TemporaryDirectory() as tmp:
        d = pathlib.Path(tmp) / "guard"; shutil.copytree(src, d, ignore=shutil.ignore_patterns("__pycache__", ".hypothesis"))
        (d / name).write_text(text[:a] + new + text[b:])
        try:
            if go([V + "/pyright"] if arm == "B" else ["blood", "check"], d): stage = "실행 전"
            else: stage = "시험" if go([V + "/python", "-m", "pytest", "-x"] if arm == "B" else ["blood", "test"], d) else "못 잡음"
        except subprocess.TimeoutExpired: stage = "시험"     # 끝나지 않음도 시험이 잡은 것으로 본다
    n = text.count("\n", 0, a) + 1
    return {"line": n, "from": text[a:b], "to": new, "code": text.splitlines()[n - 1].strip(), "stage": stage}
with cf.ThreadPoolExecutor(2) as ex: rows = list(ex.map(one, spots))
pathlib.Path(out).write_text(json.dumps(rows, ensure_ascii=False, indent=1))
print(arm, "자리", total, "뽑음", len(rows), {k: sum(r["stage"] == k for r in rows) for k in ("실행 전", "시험", "못 잡음")})
for r in rows:
    if r["stage"] == "못 잡음": print("  ", r["line"], r["from"], "->", r["to"], "|", r["code"][:110])
