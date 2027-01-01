"""B와 C에 같은 무작위 줄을 넣고 답이 갈리는 줄을 찾는다. 계획에 없던 추가 확인이다. 쓰기: fuzz.py Blood실행파일 줄수 씨앗"""
import collections, json, pathlib, random, subprocess, sys
root = pathlib.Path(__file__).resolve().parents[1]; binary, n, seed = sys.argv[1], int(sys.argv[2]), int(sys.argv[3])
R = random.Random(seed); pool = []
base = [c["input"] for c in map(json.loads, (root / "cases/cases.jsonl").read_text().splitlines())]
bits = ['null', 'true', '-1', '0', '1e3', '1E400', '-0', '9223372036854775808', '18446744073709551616', '""', '" "', '"\\ud800"', '"\\u0000"', '"가"', '[]', '{}', '[null]', '"2026-02-29T23:59:59Z"', '"2026-12-04T23:59:59-23:59"', '"0001-01-01T00:00:00Z"', '"9999-12-31T23:59:59.9Z"', '"ABSENT"', '"absent"', '"found"', '"account"', '"host"', '"at"', '"note"', ',', ':', '"', '\\', '\u00a0', '\t', ' ', '}', ']', '01', '.5', '/**/', '\x00', '٣']
import re
tok = re.compile(r'"(?:\\.|[^"\\])*"|-?\d+(?:\.\d+)?|true|false|null|[{}\[\],:]')
for _ in range(n):
    s = R.choice(base)
    for _ in range(R.choice((1, 1, 2, 3))):
        spots = list(tok.finditer(s))
        if not spots: break
        m = R.choice(spots); how = R.random()
        new = R.choice(bits) if how < .6 else "" if how < .7 else m[0] * 2 if how < .8 else R.choice(spots)[0]
        s = s[:m.start()] + new + s[m.end():]
    pool.append(s.replace("\n", " "))
def run(cmd, lines):
    p = subprocess.run(cmd, input="\n".join(lines).encode("utf-8", "surrogatepass"), capture_output=True)
    return p, [json.loads(x) for x in p.stdout.splitlines()]
pool = [s for s in pool if s.strip(" \t\r\n\x0b\x0c")]
diff = collections.defaultdict(list)
py, prow = run([sys.executable, str(root / "python/guard.py")], pool)
if py.returncode: print("파이썬판이 죽음:", py.stderr.decode()[-300:])
bl, brow = run([binary], pool)
if bl.returncode: print("Blood판이 죽음:", bl.stderr.decode()[-300:])
for s, a, b in zip(pool, prow, brow):
    a.pop("line", 0); b.pop("line", 0)
    if a != b: diff[(a.get("error", "ok"), b.get("error", "ok"))].append((s, a, b))
real = [(s, a, b) for v in diff.values() for s, a, b in v if "ok" in a or "ok" in b]   # 통과와 거절이 갈리거나 값이 다른 것
half = [x for x in real if "\\ud800" in x[0]]
print(f"씨앗 {seed}: 줄 {len(pool)}, 비교한 줄 {min(len(prow), len(brow)) - 1}, 통과가 갈리거나 값이 다름 {len(real)} (그중 짝 없는 서로게이트 {len(half)}), 둘 다 거절하고 코드만 다름 {sum(map(len, diff.values())) - len(real)}")
for s, a, b in sorted((x for x in real if x not in half), key=lambda x: len(x[0]))[:5]: print("   ", s[:300], "\n      B", str(a)[:160], "\n      C", str(b)[:160])
