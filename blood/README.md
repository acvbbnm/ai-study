# Blood

[← 목차](../README.md)

AI가 짠 코드의 오류를 실행 전에 잡도록 만든 프로그래밍 언어. OpenCode를 만든 Anomaly가 2026년 12월에 공개했다. 0.0.30에서 예제를 돌리고, 침해사고 분석 도구 [CaseStrata](https://github.com/acvbbnm/casestrata-ai-dfir)의 세 부분을 옮겼다.

## 화면으로 보기

| [검사 흐름](https://acvbbnm.github.io/ai-study/blood/) | [문법 지도](https://acvbbnm.github.io/ai-study/blood/grammar.html) |
|---|---|
| [![Blood 검사 흐름](images/flow.png)](https://acvbbnm.github.io/ai-study/blood/) | [![Blood 문법 지도](images/grammar-map.png)](https://acvbbnm.github.io/ai-study/blood/grammar.html) |

## CaseStrata 적용 결과

![항목 목록이 null일 때 파이썬 원본은 0개, Blood로 옮긴 코드는 7개로 답한다](images/null-count.png)

메일 기록의 항목 목록이 `null`이면 원본은 "항목 0개"로 보고했다. Blood에서는 `Option` 타입이라 값이 없는 경우를 처리해야 컴파일된다.

![파이썬과 Blood의 검사 시간과 읽기 시간](images/speed.png)

| | 파이썬 + pyright + Hypothesis | Blood |
|---|---|---|
| 일부러 넣은 오류 14개 중 시험 코드 없이 막은 것 | 3개 | 6개 |
| 시험까지 마친 뒤 놓친 것 | 2개 | 1개 |
| 코드 길이 | 217줄 | 305줄 |

[전체 결과와 막힌 점](docs/CaseStrata_적용.md)

## 주요 기능

| 기능 | 설명 | 파이썬 도구 |
|---|---|---|
| [증분 시험](docs/파이썬_비교.md#증분-시험) | 바뀐 코드와 이어진 시험만 실행 | pytest-testmon |
| [소유권](docs/파이썬_비교.md#소유권) | 다른 이름이 보고 있는 값을 고치면 컴파일 오류 | |
| [타입 제약](docs/파이썬_비교.md#타입-제약) | `u8 where self <= 23`처럼 값의 범위 지정 | pydantic |
| [needs와 fails](docs/파이썬_비교.md#needs와-fails) | 파일, 네트워크 사용과 오류 종류를 함수에 선언 | |
| [속성 기반 시험](docs/파이썬_비교.md#속성-기반-시험) | 무작위 입력으로 시험하고 실패한 입력을 축소 | Hypothesis |
| [JSON 검사](docs/파이썬_비교.md#json-검사) | 타입이 다른 값과 중복된 키 거절 | pydantic strict |

## 문서

- [문법](docs/문법.md): 설치, 명령어, 기본 문법, 오류 처리, 44개 항목 목록
- [파이썬 비교](docs/파이썬_비교.md): 같은 코드를 두 언어로 작성해 비교
- [CaseStrata 적용](docs/CaseStrata_적용.md): 전후 코드, 측정 결과, 막힌 점
- [문법 예제](examples/grammar/), [문법 오류 예제](examples/grammar_errors/)
- [기본 예제 8개](examples/study/), [컴파일 오류 예제 9개](examples/broken/mistakes.blood), [실행 결과](examples/output.txt)

## 제약

- pre-alpha 단계로, 새 버전에서 이전 코드가 동작하지 않을 수 있음
- 암호화와 TLS 구현은 외부 검증 전
- 메모리 검사가 일부 위험한 코드를 통과시킴
- 윈도우 지원은 실험 단계

## 참고 자료

- [Blood 공식 저장소](https://github.com/anomalyco/blood)
- [찐AI, AI를 위한 언어 블러드 직접 써봤습니다](https://www.youtube.com/watch?v=UUrTmXZd38Y)
- [Boxes and Wires, Blood Language Tutorial](https://www.youtube.com/watch?v=oE71b3brcQ8)
- [Ms Tatiana, The Blood Programming Language Explained in 10 Minutes](https://www.youtube.com/watch?v=x18sVZ5fnQU)
- [Thom Code, I Tested Its Biggest Claims](https://www.youtube.com/watch?v=aQK2uzDpwDM)
- [Joel Hooks, Why AI Makes New Programming Languages Possible Again](https://www.youtube.com/watch?v=QOGvNOcbE5U)
