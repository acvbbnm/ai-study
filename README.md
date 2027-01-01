# AI 공부 기록

AI로 개발하고 협업하는 방법을 공부하면서 정리한 문서와 실험 코드입니다.

## [AI 오케스트레이션](ai-orchestration/AI오케스트레이션/README.md)

Codex가 지시하고 Claude가 구현하고 Antigravity가 검수하도록 묶어 주는 오픈소스 `ai-dev-director`를 돌려 본 기록입니다. 실행 화면, AI끼리 주고받은 JSON, 실패 16건의 원인, 개선 설계가 있습니다.

- [AI 작동 원리](ai-orchestration/AI오케스트레이션/00_AI_작동원리.md): 토큰, 학습, 컨텍스트 창, 에이전트 루프
- [AI에게 일을 시키는 구조](ai-orchestration/AI오케스트레이션/01_AI에게_일시키는_구조_5단계.md): 프롬프트, 컨텍스트, 하네스, 루프, 그래프
- [실험 기록과 실패 16건](ai-orchestration/AI오케스트레이션/03_실험기록과_실패지점.md)
- [개선 설계 리포트](ai-orchestration/README.md)
- [AI 개발 도구 비교](ai-orchestration/AI오케스트레이션/05_AI툴비교와_TO-BE.md)

## [AI를 쓰는 팀의 협업 방식](ai-collaboration/README.md)

AI로 개인의 작업은 빨라졌는데 팀 전체는 그만큼 빨라지지 않는 문제를 다룬 글입니다. 협업 플랫폼을 설계하면서 생각이 바뀐 과정과 지금까지의 결론을 한 문서에 정리했습니다.

- [설계하면서 생각이 바뀐 지점](ai-collaboration/README.md#2-생각이-바뀐-지점)
- [만들어 본 시제품 여덟 개와 한계](ai-collaboration/README.md#시제품-여덟-개)
- [찾아본 연구와 회사 사례](ai-collaboration/README.md#찾아본-연구와-사례)

## [Blood 언어](blood/README.md)

AI가 짠 코드의 실수를 실행 전에 잡으려고 만든 프로그래밍 언어 Blood를 배운 기록입니다. 직접 돌려 본 예제 코드와 출력 결과가 함께 있습니다.

- [설치와 기본 문법](blood/Blood공부/02_설치와_첫_프로그램.md)
- [파이썬과 다른 점 여섯 가지](blood/Blood공부/03_파이썬과_무엇이_다른가.md)
- [CaseStrata 일부를 Blood로 옮긴 결과](blood/Blood공부/04_내_프로젝트로_해_본_결과.md): CaseStrata는 직접 만든 침해사고 증거 분석 도구
- [예제 코드](blood/examples/)
