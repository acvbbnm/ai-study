"""규칙을 한 줄도 적지 않고 칸 이름과 형만 적었을 때, 기본 동작이 무엇을 막는가 (파이썬 쪽)."""
import json, sys
from datetime import datetime
from typing import Annotated, Any
import msgspec
from pydantic import AwareDatetime, BaseModel, ConfigDict, NonNegativeInt

class Strict(BaseModel):
    model_config = ConfigDict(strict=True)
    at: AwareDatetime
    count: NonNegativeInt

class Spec(msgspec.Struct):
    at: Annotated[datetime, msgspec.Meta(tz=True)]
    count: Annotated[int, msgspec.Meta(ge=0)]

def plain(text: str) -> Any:                        # 흔히 쓰는 모양
    r = json.loads(text)
    return datetime.fromisoformat(r["at"]), r["count"]

def usual(text: str) -> Any:                        # dict.get과 기본값
    r = json.loads(text)
    return datetime.fromisoformat(r.get("at") or "2000-01-01"), int(r.get("count") or 0)

for line in sys.stdin.read().splitlines():
    name, text = line.split("\t"); out = []
    for read in (plain, usual, Strict.model_validate_json, lambda t: msgspec.json.decode(t, type=Spec)):
        try: read(text); out.append("통과")
        except Exception: out.append("막음")
    print(name, *out, sep="\t")
