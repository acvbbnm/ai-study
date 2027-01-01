"""서로 상관없는 함수 100개와 시험 100개, 규칙 하나를 함께 쓰는 함수 둘을 만든다. 실행: python make.py"""
lines = ["namespace rerun", ""]
for i in range(100):
    lines += [f"fn item_{i}() -> u64 {{ {i} }}", f'test "item {i}" {{ assert item_{i}() == {i} }}', ""]
lines += [
    "// 잠금 규칙 하나를 두 함수가 함께 쓴다",
    "fn limit() -> u64 { 5 }",
    "fn locked(fails: u64) -> bool { fails >= limit() }",
    "fn left(fails: u64) -> u64 { if locked(fails) { 0 } else { limit() - fails } }",
    "",
    'test "다섯 번 틀리면 잠긴다" { assert locked(5) }',
    'test "두 번 틀리면 세 번 남는다" { assert left(2) == 3 }',
    "",
]
open("rerun.blood", "w").write("\n".join(lines))
