# 부록: CaseStrata 실험의 세부 기록

[4장](../Blood공부/04_내_프로젝트로_해_본_결과.md)에 적은 결과의 근거다.

| 경로 | 내용 |
|---|---|
| [01_규칙.md](01_규칙.md) | 옮긴 세 부분의 규칙 |
| [02_실험계획.md](02_실험계획.md) | 구현보다 먼저 적은 비교 대상과 판단 기준 |
| [03_결과.md](03_결과.md) | 전체 결과, 막힌 점, 원본에서 찾은 것 |
| `python/`, `blood/guard/` | 검사를 단단히 건 파이썬판과 Blood판 |
| `cases/`, `defaults/`, `tools/`, `results/` | 미리 만든 시험, 기본 동작 확인, 실험 도구, 원본 기록 |

```sh
cd python && pip install pytest hypothesis pyright && pyright && python -m pytest
cd ../blood/guard && blood check && blood test && blood build -o guard
```
