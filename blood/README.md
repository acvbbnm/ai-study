# Blood 공부 기록

[← AI 공부 목차](../README.md)

AI 시대에 맞춰 나온 새 프로그래밍 언어 **[Blood](https://github.com/anomalyco/blood)** 를 공부한 기록.
어떤 언어이고, 어떻게 쓰고, 파이썬과 무엇이 다른지 예제를 돌려 보며 정리했다. 끝에는 내 프로젝트 [CaseStrata](https://github.com/acvbbnm/casestrata-ai-dfir)의 일부를 직접 옮겨 본 결과를 붙였다.

---

## 1. 한눈에 보기

| 질문 | 답 | 자세히 |
|---|---|---|
| Blood는 어떤 언어인가? | AI가 짠 코드의 실수를 기계가 먼저 잡고, 다시 확인하는 시간을 줄이려고 만든 언어. OpenCode를 만든 회사가 2026년 12월에 공개했다 | [1장](Blood공부/01_Blood는_어떤_언어인가.md) |
| 어떻게 쓰나? | `blood new`로 만들고, `blood check`로 검사하고, `blood test`로 시험한다 | [2장](Blood공부/02_설치와_첫_프로그램.md) |
| 파이썬과 무엇이 다른가? | 파이썬이 그냥 지나가는 실수를 실행하기 전에 막는다 | [3장](Blood공부/03_파이썬과_무엇이_다른가.md) |
| 내 프로젝트에 써 보니? | JSON을 읽는 자리가 깐깐해지고 재확인이 빨라졌다. 생각이 틀린 코드는 여전히 시험이 잡았다 | [4장](Blood공부/04_내_프로젝트로_해_본_결과.md) |
| 지금 써도 되나? | 배우기에는 좋고, 실제 서비스에는 아직 이르다 | [5장](Blood공부/05_주의할_점과_쓸_곳.md) |

## 2. 가장 먼저 볼 예

시각 자리에 25가 들어왔다.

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

파이썬에서는 이 값이 한참 뒤에 엉뚱한 곳에서 말썽을 부린다. Blood에서는 실행도 되지 않는다.

## 3. 배운 점

### Blood가 잘하는 것
- **바뀐 것만 다시 시험한다.** 시험 102개 가운데 함수 하나를 고치니 1개만, 함께 쓰는 규칙을 고치니 이어진 2개만 다시 돌았다.
- **무엇을 건드리는지 첫 줄에 적게 한다.** 파일이나 인터넷을 쓰면 `needs`에 적어야 한다. 시험할 때는 그 자리에 가짜를 끼운다.
- **실패를 모른 척하지 못한다.** 실패할 수 있는 함수는 그냥 부를 수 없다.
- **확인하지 않은 값은 못 쓴다.** 밖에서 온 숫자는 규칙에 맞는지 확인해야 쓸 수 있다.
- **실패한 입력을 가장 작게 줄여 준다.** 535줄에서 난 실패를 1줄로 줄여 보여 줬다.

### Blood가 해 주지 않는 것
- **생각이 틀린 것은 모른다.** 무엇이 맞는지는 시험으로 적어야 한다.
- **파이썬으로도 되는 일이 많다.** 도구를 붙이면 대부분 비슷하게 된다. 다른 것은 처음부터 켜져 있다는 점이다.
- **아직 극초기다.** 자주 바뀌고, 라이브러리가 적고, 메모리 검사에도 빈틈이 남아 있다.

### 그래서
지금 CaseStrata를 Blood로 옮기지는 않는다. 대신 [파이썬에 가져갈 여섯 가지](Blood공부/05_주의할_점과_쓸_곳.md#당장-파이썬에-가져갈-것)를 정리했다.

## 4. 문서

| 장 | 내용 |
|---|---|
| [1. Blood는 어떤 언어인가](Blood공부/01_Blood는_어떤_언어인가.md) | 누가 왜 만들었나, 지금 어느 단계인가, 소개 문구를 쉬운 말로 |
| [2. 설치와 첫 프로그램](Blood공부/02_설치와_첫_프로그램.md) | 설치, 첫 파일 읽기, 기본 문법, 실패를 다루는 법 |
| [3. 파이썬과 무엇이 다른가](Blood공부/03_파이썬과_무엇이_다른가.md) | 여섯 가지 차이를 같은 일을 하는 코드로 나란히 |
| [4. 내 프로젝트로 해 본 결과](Blood공부/04_내_프로젝트로_해_본_결과.md) | CaseStrata 일부의 전과 후, 달라진 것과 그대로인 것 |
| [5. 주의할 점과 쓸 만한 곳](Blood공부/05_주의할_점과_쓸_곳.md) | 조심할 것, 써 본 소감, 파이썬에 가져갈 것 |
| [6. 참고한 자료](Blood공부/06_참고한_자료.md) | 바탕으로 삼은 영상과 더한 부분, 공식 문서 |

**바탕으로 삼은 영상**: [찐AI, 열흘 만에 스타 3만 개, AI를 위한 언어 블러드 직접 써봤습니다](https://www.youtube.com/watch?v=UUrTmXZd38Y). 이 영상의 흐름을 뼈대로 삼고 공식 문서, 직접 돌린 예제, 파이썬 비교, 내 프로젝트 결과를 더했다. 장마다 어디까지가 영상이고 어디부터 더한 것인지 적어 두었다.

## 5. 폴더 구성

| 경로 | 내용 |
|---|---|
| [`Blood공부/`](Blood공부/) | 위 문서 1~6장 |
| [`examples/study/`](examples/study/) | 배우는 예제 여덟 개 |
| [`examples/broken/`](examples/broken/) | 일부러 틀린 코드 아홉 가지. `blood check`가 무엇을 막는지 본다 |
| [`examples/shrink/`](examples/shrink/), [`examples/rerun/`](examples/rerun/) | 실패를 줄여 주는 시험, 바뀐 것만 다시 하는 시험 |
| [`examples/python/`](examples/python/) | 같은 일을 하는 파이썬 코드 |
| [`examples/output.txt`](examples/output.txt) | 예제를 돌려 나온 글 전체 |
| [`appendix/`](appendix/) | CaseStrata 실험의 규칙, 계획, 채점 기록, 두 판의 코드 |

직접 돌려 보려면 이 `blood` 폴더에서:

```sh
cd examples/study && blood test      # 배우는 예제
cd ../broken && blood check          # 일부러 틀린 코드
```

## 6. 만든 방법과 라이선스

- 질문과 방향은 김병우, 조사와 코드와 글은 Claude.
- [Blood](https://github.com/anomalyco/blood) 0.0.30 (MIT), [CaseStrata](https://github.com/acvbbnm/casestrata-ai-dfir) 1.0.0 (Apache-2.0).
- 이 폴더의 코드와 문서는 [Apache-2.0](LICENSE).
