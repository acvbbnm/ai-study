# AI 공부 기록

AI의 기초와 개발 도구, 새 언어, 팀 협업 방식을 공부하고 실험한 기록이다. 그림을 누르면 움직여 볼 수 있는 화면이 열린다.

[전체 화면 열기](https://acvbbnm.github.io/ai-study/)

## AI 기초

| [회귀와 경사 하강](https://acvbbnm.github.io/ai-study/ai-basics/gradient/) | [신경망과 역전파](https://acvbbnm.github.io/ai-study/ai-basics/neural/) |
|---|---|
| [![점에 직선을 맞추는 경사 하강](images/gradient.gif)](https://acvbbnm.github.io/ai-study/ai-basics/gradient/) | [![숫자를 읽는 신경망](images/neural.gif)](https://acvbbnm.github.io/ai-study/ai-basics/neural/) |
| [K-means와 PCA](https://acvbbnm.github.io/ai-study/ai-basics/clusters/) | [트랜스포머와 LLM](https://acvbbnm.github.io/ai-study/ai-basics/transformer/) |
| [![점이 묶음으로 나뉘는 K-means](images/clusters.gif)](https://acvbbnm.github.io/ai-study/ai-basics/clusters/) | [![다음 단어를 고르며 글을 쓰는 트랜스포머](images/transformer.gif)](https://acvbbnm.github.io/ai-study/ai-basics/transformer/) |
| [GAN과 확산 모델](https://acvbbnm.github.io/ai-study/ai-basics/generative/) | [AI 보안](https://acvbbnm.github.io/ai-study/ai-basics/security/) |
| [![노이즈에서 손글씨 숫자가 나오는 확산 모델](images/generative.gif)](https://acvbbnm.github.io/ai-study/ai-basics/generative/) | [![픽셀을 조금 바꿔 숫자 판독을 속이는 화면](images/security.gif)](https://acvbbnm.github.io/ai-study/ai-basics/security/) |

AI가 데이터에서 배우는 과정을 계산이 보이는 화면으로 정리했다.

- 점을 놓고 학습률을 바꾸며 직선이 맞아 가는 과정 확인
- 숫자를 그리면 신호가 신경망의 층을 지나 답이 나오는 과정 확인
- 시험 숫자 10,000장에서 정확도 96.84%
- K-means로 점을 묶고, PCA로 784개 값을 2개로 줄여 숫자 400장을 지도에 배치
- 매개변수 123,968개짜리 트랜스포머를 학습시켜 토큰, 어텐션, 다음 단어의 확률 확인
- 두 신경망이 겨루는 GAN을 화면에서 학습시키고, 매개변수 210,161개짜리 확산 모델로 노이즈에서 숫자 생성
- 적대적 예제, 백도어, 프롬프트 인젝션을 작은 모델에 실험하고 방어 학습의 효과 비교

[회귀와 경사 하강](ai-basics/README.md#회귀와-경사-하강) · [신경망과 역전파](ai-basics/README.md#신경망과-역전파) · [K-means와 PCA](ai-basics/README.md#k-means와-pca) · [트랜스포머와 LLM](ai-basics/README.md#트랜스포머와-llm) · [GAN과 확산 모델](ai-basics/README.md#gan과-확산-모델) · [AI 보안](ai-basics/README.md#ai-보안) · 학습 코드: [신경망](ai-basics/neural/train.py), [트랜스포머](ai-basics/transformer/train.py), [확산 모델](ai-basics/generative/train.py), [적대적 예제와 백도어](ai-basics/security/digits.py), [프롬프트 인젝션](ai-basics/security/inject.py)

## AI 오케스트레이션

[![14분 25초 실행을 다시 재생하는 화면](images/orchestration.gif)](https://acvbbnm.github.io/ai-study/ai-orchestration/)

Codex가 지시하고 Claude가 구현하고 Antigravity가 검수하는 오픈소스 `ai-dev-director`로 개발 과제를 세 번 실행했다.

- 세 번째 실험의 첫 단계에서 검수는 네 번 모두 통과, 최종 판정은 네 번 모두 실패
- 실행 기록을 추적해 실패 16건을 환경, 프롬프트, 컨텍스트, 하네스, 루프, 그래프로 분류
- 세션 유지와 사람 승인 단계를 넣은 개선 구조 설계

[AI 작동 원리](ai-orchestration/AI오케스트레이션/00_AI_작동원리.md) · [하네스, 루프, 그래프](ai-orchestration/AI오케스트레이션/01_AI에게_일시키는_구조_5단계.md) · [실패 16건 분석](ai-orchestration/AI오케스트레이션/03_실험기록과_실패지점.md) · [개선 설계](ai-orchestration/README.md) · [도구 비교](ai-orchestration/AI오케스트레이션/05_AI툴비교와_TO-BE.md)

## Blood

| [검사 흐름](https://acvbbnm.github.io/ai-study/blood/) | [문법 지도](https://acvbbnm.github.io/ai-study/blood/grammar.html) |
|---|---|
| [![잘못된 값이 파이썬과 Blood의 검사를 지나는 화면](images/blood-flow.gif)](https://acvbbnm.github.io/ai-study/blood/) | [![Blood 문법 44개를 눌러 보는 화면](images/blood-grammar.gif)](https://acvbbnm.github.io/ai-study/blood/grammar.html) |

Blood는 AI가 짠 코드의 오류를 실행 전에 잡도록 만든 프로그래밍 언어다. 예제로 문법을 익히고, 침해사고 분석 도구 [CaseStrata](https://github.com/acvbbnm/casestrata-ai-dfir)의 세 부분을 옮겨 파이썬과 비교했다.

- 옮기면서 CaseStrata의 버그 4개 발견
- 일부러 넣은 오류 14개 중 시험 코드 없이 막은 것: 파이썬 3개, Blood 6개
- 바뀐 것이 없을 때 다시 검사하는 시간: 파이썬 3.5초, Blood 0.02초

[문법 44개](blood/docs/문법.md) · [파이썬 비교](blood/docs/파이썬_비교.md) · [CaseStrata 적용](blood/docs/CaseStrata_적용.md) · [예제 코드](blood/examples/)

## AI 팀 협업

| [일이 쌓이는 곳](https://acvbbnm.github.io/ai-study/ai-collaboration/) | [백신 회사 설계도](https://acvbbnm.github.io/ai-study/ai-collaboration/company/) |
|---|---|
| [![코드가 검토와 승인 앞에 쌓이는 모형](images/collaboration.gif)](https://acvbbnm.github.io/ai-study/ai-collaboration/) | [![가상 백신 회사에서 제품, 돈, 정보가 오가는 화면](images/company.gif)](https://acvbbnm.github.io/ai-study/ai-collaboration/company/) |

AI로 늘어난 코드가 팀의 출시로 이어지지 않는 원인을 조사하고, 이를 줄이는 협업 도구를 설계했다.

- 검토가 막히는 원인을 일손, 정보, 권한, 고객 확인으로 분류
- 설계와 다른 변경을 찾아 주는 도구를 여덟 가지 시제품으로 제작
- 직원 150명의 가상 백신 회사에서 팀, 사람, AI가 이어지는 구조 설계
- 시제품의 한계와 회사 사례를 비교해 팀에 적용할 협업 방식 정리

[원인 분석](ai-collaboration/README.md#병목의-원인) · [도구 설계](ai-collaboration/README.md#도구-설계) · [시제품](ai-collaboration/README.md#시제품) · [연구와 사례](ai-collaboration/README.md#연구와-사례)
