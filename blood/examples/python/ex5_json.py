"""예제 5의 파이썬판. 실행: python ex5_json.py  (pip install pydantic)"""
import json
from dataclasses import dataclass

from pydantic import BaseModel, ConfigDict, NonNegativeInt, ValidationError

LINES = {
    "정상": '{"user":"kim","count":3}',
    "문자열": '{"user":"kim","count":"3"}',
    "음수": '{"user":"kim","count":-3}',
    "null": '{"user":"kim","count":null}',
    "같은 이름 두 번": '{"user":"kim","count":1,"count":9}',
}


@dataclass
class Attempt:
    user: str
    count: int


class StrictAttempt(BaseModel):
    model_config = ConfigDict(strict=True)
    user: str
    count: NonNegativeInt


for name, line in LINES.items():
    plain = Attempt(**json.loads(line))
    try:
        strict = f"읽음 {StrictAttempt.model_validate_json(line).count}"
    except ValidationError:
        strict = "거절"
    print(f"{name}: 기본 json 읽음 {plain.count!r} / pydantic strict {strict}")
