# AI 공부 기록

AI 개발 도구와 새 언어, 팀 협업 방식을 공부하고 직접 실험한 기록이다.

## AI 오케스트레이션

![Codex, Claude, Antigravity가 작업하는 실행 화면](ai-orchestration/AI오케스트레이션/assets/gui/06_stage_review_antigravity.jpg)

Codex가 지시하고 Claude가 구현하고 Antigravity가 검수하는 오픈소스 `ai-dev-director`로 개발 과제를 세 번 실행했다.

- 세 번째 실험의 첫 단계에서 검수는 네 번 모두 통과, 최종 판정은 네 번 모두 실패
- 실행 기록을 추적해 실패 16건을 환경, 프롬프트, 컨텍스트, 하네스, 루프, 그래프로 분류
- 세션 유지와 사람 승인 단계를 넣은 개선 구조 설계

[AI 작동 원리](ai-orchestration/AI오케스트레이션/00_AI_작동원리.md) · [하네스, 루프, 그래프](ai-orchestration/AI오케스트레이션/01_AI에게_일시키는_구조_5단계.md) · [실패 16건 분석](ai-orchestration/AI오케스트레이션/03_실험기록과_실패지점.md) · [개선 설계](ai-orchestration/README.md) · [도구 비교](ai-orchestration/AI오케스트레이션/05_AI툴비교와_TO-BE.md)

## Blood

![항목 목록이 null일 때 파이썬 원본은 0개, Blood로 옮긴 코드는 7개로 답한다](blood/images/null-count.png)

Blood는 AI가 짠 코드의 오류를 실행 전에 잡도록 만든 프로그래밍 언어다. 예제로 문법을 익히고, 침해사고 분석 도구 [CaseStrata](https://github.com/acvbbnm/casestrata-ai-dfir)의 세 부분을 옮겨 파이썬과 비교했다.

- 옮기면서 CaseStrata의 버그 4개 발견
- 일부러 넣은 오류 14개 중 시험 코드 없이 막은 것: 파이썬 3개, Blood 6개
- 바뀐 것이 없을 때 다시 검사하는 시간: 파이썬 3.5초, Blood 0.02초

[문법](blood/docs/문법.md) · [파이썬 비교](blood/docs/파이썬_비교.md) · [CaseStrata 적용](blood/docs/CaseStrata_적용.md) · [예제 코드](blood/examples/)

## AI 팀 협업

![AI 도입 뒤 커밋 240%, 출시 30%, 합치기까지 걸린 시간 56.1% 증가](ai-collaboration/images/team-speed.png)

AI로 늘어난 코드가 팀의 출시로 이어지지 않는 원인을 조사하고, 이를 줄이는 협업 도구를 설계했다.

- 검토가 막히는 원인을 일손, 정보, 권한, 고객 확인으로 분류
- 설계와 다른 변경을 찾아 주는 도구를 여덟 가지 시제품으로 제작
- 시제품의 한계와 회사 사례를 비교해 팀에 적용할 협업 방식 정리

[원인 분석](ai-collaboration/README.md#병목의-원인) · [도구 설계](ai-collaboration/README.md#도구-설계) · [시제품](ai-collaboration/README.md#시제품) · [연구와 사례](ai-collaboration/README.md#연구와-사례)
