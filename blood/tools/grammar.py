"""examples/grammar와 examples/grammar_errors를 검사하고 문법 지도(grammar.html)와 문법.md의 목록을 갱신한다.
실행: python tools/grammar.py   (필요한 것: blood 0.0.30)"""
import json, pathlib, re, subprocess, sys

root = pathlib.Path(__file__).resolve().parent.parent
good, bad = root / "examples/grammar", root / "examples/grammar_errors"
ORDER = ["값", "타입", "묶음", "제어", "함수", "오류", "자원", "소유권", "구성", "동시 실행"]

def blood(where, *args):
    r = subprocess.run(["blood", *args], cwd=where, capture_output=True, text=True)
    return r.stdout + r.stderr

out = blood(good, "test")
if "failed=0" not in out or "refused=0" not in out:
    sys.exit(out)
print(out.strip().splitlines()[-1])

errors = {}
for code, text, name in re.findall(r"rejected (\w+): (.*?) \(errors[:.][^)]*\) at (\w+)\.blood", blood(bad, "check")):
    errors[name] = (code, text.replace("errors." + name + ".", ""))

def asserts(src):
    for line in re.findall(r"assert (.+)", src):
        depth, cut, quote = 0, None, False
        for i, ch in enumerate(line):
            if ch == '"' and line[i - 1] != "\\": quote = not quote
            if quote: continue
            depth += ch in "([{"; depth -= ch in ")]}"
            if depth == 0 and line[i:i + 4] == " == ": cut = i
        if cut:
            call, value = line[:cut], line[cut + 4:]
            while call.startswith("(") and call.endswith(")"): call = call[1:-1]
            yield [re.sub(r"\)\?$", ")", call).replace('\\"', '"'), value]

items = []
for f in sorted(good.glob("*.blood")):
    if f.stem == "package": continue
    src = f.read_text()
    g, n, d = re.search(r"^// (.+?) \| (.+?) \| (.+)$", src, re.M).groups()
    body = src.split("\n", 3)[3]
    shown = body if f.stem in ("test_block", "property") else re.split(r'^test "', body, flags=re.M)[0]
    item = {"g": g, "i": f.stem, "n": n, "d": d, "c": shown.strip(), "r": list(asserts(body))}
    if f.stem in errors:
        item["bad"] = {"c": (bad / f.name).read_text().split("\n", 2)[2].strip(), "t": errors[f.stem][0], "e": errors[f.stem][1]}
    items.append(item)
missing = {f.stem for f in bad.glob("*.blood")} - {"package"} - set(errors)
if missing: sys.exit(f"오류가 나지 않은 예제: {missing}")
items.sort(key=lambda x: ORDER.index(x["g"]))

page = root / "grammar.html"
data = json.dumps(items, ensure_ascii=False).replace("</", "<\\/")
page.write_text(re.sub(r"/\*DATA\*/.*?/\*END\*/", lambda _: f"/*DATA*/{data}/*END*/", page.read_text(), flags=re.S))

doc = root / "docs/문법.md"
rows = "\n".join(f"| {x['g']} | [{x['n']}](../examples/grammar/{x['i']}.blood) | {x['d']} |".replace("\\", "") for x in items)
doc.write_text(re.sub(r"(<!-- 목록 -->\n).*?(<!-- 목록 끝 -->)", lambda m: f"{m[1]}\n| 분류 | 문법 | 설명 |\n|---|---|---|\n{rows}\n\n{m[2]}", doc.read_text(), flags=re.S))
print(len(items), "개 항목,", len(errors), "개 오류 예제")
