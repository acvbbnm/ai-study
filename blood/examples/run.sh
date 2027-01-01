#!/usr/bin/env bash
# 문서에 적은 결과를 다시 만든다. 실행: cd examples && ./run.sh > output.txt 2>&1
# 필요한 것: blood 0.0.30, python 3.12+, pip install pytest hypothesis pydantic pyright
cd "$(dirname "$0")" || exit 1
TIMEFORMAT='  걸린 시간 %R초'
say() { printf '\n## %s\n' "$*"; }
export XDG_CACHE_HOME="$(mktemp -d)"     # 저장된 결과 없이 처음부터 시작한다
blood --version

say 'study: 예제 1~8'
(cd study && blood check && blood run && blood test)
say 'broken: 일부러 틀린 코드'
(cd broken && blood check)
say 'shrink: 실패한 입력을 줄이기'
(cd shrink && blood test)

say 'rerun: 처음'
cd rerun && python make.py
time blood test
say 'rerun: 그대로 다시'
time blood test
say 'rerun: item_7만 다르게 씀'
sed -i 's/fn item_7() -> u64 { 7 }/fn item_7() -> u64 { 3 + 4 }/' rerun.blood
time blood test
say 'rerun: 함께 쓰는 잠금 규칙을 5에서 4로'
sed -i 's/fn limit() -> u64 { 5 }/fn limit() -> u64 { 4 }/' rerun.blood
time blood test
python make.py
cd ..

say '파이썬판'
for f in ex2_types ex3_errors ex4_services ex5_json ex8_ownership; do echo "[$f]"; python "python/$f.py"; done
echo '[pyright strict]'; (cd python && pyright ex2_types.py ex3_errors.py ex8_ownership.py)
echo '[ex6_property]'; python -m pytest -q -p no:cacheprovider python/ex6_property.py | grep -E 'rows=|assert|failed'
