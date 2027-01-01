"""예제 3의 파이썬판. 실행: python ex3_errors.py"""


def minutes(text: str) -> int:
    n = int(text)                   # 숫자가 아니면 ValueError. 함수의 첫 줄에는 안 적혀 있다
    if n > 1440:
        raise ValueError("1440분까지만 됩니다")
    return n


def twice(text: str) -> int:
    return minutes(text) * 2        # 실패할 수 있다는 것을 잊어도 그대로 돌아간다


print(twice("90"))
try:
    print(twice("abc"))
except ValueError as e:
    print("실행해 봐야 안다:", e)
