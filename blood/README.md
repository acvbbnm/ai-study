# Blood 공부 기록

[← AI 공부 목차](../README.md)

[Blood](https://github.com/anomalyco/blood)는 AI가 짠 코드의 실수를 실행 전에 잡으려고 만든 프로그래밍 언어다. OpenCode를 만든 회사가 2026년 12월에 공개했다. 설치와 문법, 파이썬과 다른 점을 예제로 정리하고, 내 프로젝트 [CaseStrata](https://github.com/acvbbnm/casestrata-ai-dfir)의 일부를 옮겨 봤다.

## 문서

| 장 | 내용 |
|---|---|
| [1. Blood는 어떤 언어인가](Blood공부/01_Blood는_어떤_언어인가.md) | 만든 사람과 이유, 공식 소개 문구 풀이 |
| [2. 설치와 첫 프로그램](Blood공부/02_설치와_첫_프로그램.md) | 설치, 자주 쓰는 명령, 기본 문법, 실패를 다루는 법 |
| [3. 파이썬과 무엇이 다른가](Blood공부/03_파이썬과_무엇이_다른가.md) | 차이 여섯 가지를 같은 일을 하는 코드로 비교 |
| [4. 내 프로젝트로 해 본 결과](Blood공부/04_내_프로젝트로_해_본_결과.md) | CaseStrata 세 부분의 전과 후 |
| [5. 주의할 점과 쓸 만한 곳](Blood공부/05_주의할_점과_쓸_곳.md) | 아직 부족한 점, 파이썬에 가져갈 여섯 가지 |
| [6. 참고한 자료](Blood공부/06_참고한_자료.md) | 영상 다섯 편과 공식 문서 |

## 예: 시각 자리에 25를 넣으면

파이썬은 그대로 만들고, Blood는 실행 전에 막는다.

<table>
<tr><th>파이썬</th><th>Blood</th></tr>
<tr><td>

```python
@dataclass
class Login:
    user: str
    hour: int      # 0~23이어야 한다

Login("kim", 25)   # 그대로 만들어진다
```

</td><td>

```rust
type Hour = u8 where self <= 23

fn closing() -> Hour { 25 }
// ✗ 막힘: this value is always above 23
```

</td></tr>
</table>

## 배운 점

- 바뀐 것과 이어진 시험만 다시 돌린다. 시험 102개 가운데 함수 하나를 고치니 1개만 다시 돌았다.
- 파일이나 인터넷을 쓰는 함수는 `needs`에 적어야 한다. 시험할 때는 그 자리에 가짜를 끼운다.
- 실패할 수 있는 함수는 실패를 어떻게 할지 적어야 부를 수 있다.
- 밖에서 온 숫자는 규칙에 맞는지 확인해야 쓸 수 있다.
- 시험이 실패하면 입력을 줄여 보여 준다. 535줄에서 난 실패가 1줄로 줄었다.
- 규칙 자체를 잘못 생각한 코드는 잡지 못한다. 그것은 시험으로 적어야 한다.
- 라이브러리가 적고 자주 바뀐다. 파이썬도 도구를 붙이면 비슷한 검사를 대부분 할 수 있어서 CaseStrata는 옮기지 않았다.

## 예제 돌리기

Blood를 [설치](Blood공부/02_설치와_첫_프로그램.md#설치)한 뒤 이 `blood` 폴더에서 실행한다.

```sh
cd examples/study && blood test      # 배우는 예제 여덟 개
cd ../broken && blood check          # 일부러 틀린 코드 아홉 가지
```

| 경로 | 내용 |
|---|---|
| [`examples/python/`](examples/python/) | 같은 일을 하는 파이썬 코드 |
| [`examples/shrink/`](examples/shrink/) | 실패한 입력을 줄여 주는 시험 |
| [`examples/rerun/`](examples/rerun/) | 바뀐 것만 다시 하는 시험 |
| [`examples/output.txt`](examples/output.txt) | 예제 실행 결과 |
| [`appendix/`](appendix/) | CaseStrata 실험의 규칙, 계획, 코드, 채점 기록 |
