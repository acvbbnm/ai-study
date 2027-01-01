"""예제 8의 파이썬판: 사본이라고 생각한 것. 실행: python ex8_ownership.py"""

original = ["disk.img", "memory.raw"]
backup = original                   # 사본이 아니라 같은 목록에 이름이 하나 더 붙는다
original.append("edited.txt")
print(backup)
