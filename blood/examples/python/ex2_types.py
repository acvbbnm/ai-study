"""예제 2의 파이썬판. 실행: python ex2_types.py"""
from dataclasses import dataclass


@dataclass
class Login:
    user: str
    hour: int          # 0~23이어야 하지만 타입은 그 사실을 모른다
    outcome: str       # "ok", "wrong_password", "locked"


def say(outcome: str) -> str | None:
    if outcome == "ok":
        return "성공"
    if outcome == "wrong_password":
        return "비밀번호 틀림"
    # "locked"를 빠뜨렸지만 아무도 알려 주지 않는다


print(Login("kim", 25, "ok"))       # 25시가 그대로 들어간다
print(say("locked"))                # None
