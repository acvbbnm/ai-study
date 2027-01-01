# CaseStrata 적용

[← Blood](../README.md)

[CaseStrata](https://github.com/acvbbnm/casestrata-ai-dfir)는 침해사고 증거를 모아 분석하는 파이썬 도구다. 아래 세 부분을 Blood로 옮겼다. 같은 규칙으로 타입 검사와 속성 기반 시험을 갖춘 파이썬 버전도 만들어 비교했다.

| 부분 | 기능 |
|---|---|
| 증거 인수인계 | 누가 누구에게 언제 증거를 넘겼는지 기록 |
| 메일 열람 기록 | 열어 본 메일 수 집계 |
| 흔적 없음 판단 | 해당 컴퓨터, 계정, 시간대를 모두 조사했는지 확인 |

## 측정 결과

![파이썬과 Blood의 검사 시간과 읽기 시간](../images/speed.png)

| | 파이썬 | Blood |
|---|---|---|
| 일부러 넣은 오류 14개 중 시험 코드 없이 막은 것 | 3개 | 6개 |
| 시험까지 마친 뒤 놓친 것 | 2개 | 1개 |
| 첫 검사와 시험 | 3.2초 | 5.5초 |
| 변경 없이 다시 검사 | 3.5초 | 0.02초 |
| 한 줄 수정 후 다시 검사 | 3.5초 | 0.5초 |
| 기록 105,600줄 읽기 | 3.4초 | 0.29초 |
| 코드 길이 | 217줄 | 305줄 |

- Blood가 더 막은 3개는 모두 JSON 입력 오류다. 이 중 2개는 pydantic strict로도 막을 수 있다.
- 다른 컴퓨터의 조사 기록을 근거로 쓰는 것 같은 판단 오류는 두 언어 모두 시험에서 잡았다.
- 읽기 속도 차이는 주로 컴파일 언어와 인터프리터의 차이다.

## 메일 수 집계

항목 목록이 `null`이면 개수를 알 수 없는데, 원본은 빈 목록으로 바꿔 0개로 집계했다.

```python
def _list(value):
    return value if isinstance(value, list) else []

items = sum(len(_list(f.get("FolderItems"))) for f in folders)
```

Blood에서는 `.None`을 따로 처리한다.

```rust
for f in list {
    match f.items {
        .Some(items) => sum += items.len()
        .None => return .None
    }
}
```

| 입력 | 원본 | Blood |
|---|---|---|
| 항목 목록 `null`, 전체 수 7 | 항목 0개 | 7 |
| 항목 목록 `null`, 전체 수 없음 | 항목 0개 | 모름 |

## 필수 값 검사

원본은 필수 여부를 확인하기 전에 `None`을 반환해, 증거를 넘긴 사람이 비어 있어도 통과시켰다.

```python
def _text_of(value, field, most, required=True):
    if value is None or (...):
        return None
```

Blood에서는 `str`이 필수, `Option<str>`이 선택이다.

```rust
struct CustodyIn {
    kind: str, action: Action, target: str, at: str, handed_by: str, received_by: str,
    receipt_ref: Option<str>, note: Option<str>,
}
```

## 발견한 버그

CaseStrata 원본에서 찾았고, 아직 수정하지 않았다.

| 위치 | 증상 |
|---|---|
| 메일 수 집계 | 항목 목록이 `null`이면 0개로 보고 |
| 증거 인수인계 | 넘긴 사람, 받은 사람, 대상이 `null`이어도 통과 |
| 시각 변환 | 1년이나 9999년 경계에서 `OverflowError` 발생 |
| 흔적 없음 판단 | 다른 컴퓨터와 계정의 조사 기록을 근거로 써도 저장 |

## 막힌 점

| 문제 | 처리 |
|---|---|
| 표준 `parse_rfc3339`가 1677~2262년만 지원하고 윤초를 허용 | 시각 파서를 50줄 정도로 작성 |
| `Option` 필드에서 누락과 `null`이 구분되지 않음 | 구분하는 코드를 별도로 작성 |
| 짝이 없는 서로게이트 `"\ud800"`이 오류 없이 `�`로 바뀜 | 미해결 |
| EVTX, MFT, 레지스트리 파서를 찾지 못함 | 전체 이식 보류 |

## 파이썬에 적용할 점

| 항목 | 도구 |
|---|---|
| 외부 입력을 엄격하게 검사 | pydantic strict |
| 모르는 값을 0으로 바꾸지 않기 | `None`을 유지하고 사용하는 곳에서 처리 |
| 무작위 입력으로 조건 검사 | Hypothesis |
| 변경된 시험만 실행 | pytest-testmon |
| 실행 전 타입 검사 | pyright strict |
