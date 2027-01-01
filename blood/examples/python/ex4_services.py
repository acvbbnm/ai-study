"""예제 4의 파이썬판. 실행: python ex4_services.py"""
from pathlib import Path
from unittest.mock import patch


def lock_minutes() -> int:          # 파일을 읽는다는 사실이 첫 줄에 안 보인다
    try:
        return int(Path("lock.txt").read_text())
    except (OSError, ValueError):
        return 10


with patch.object(Path, "read_text", return_value="30\n"):   # 안에서 무엇을 부르는지 알아야 바꿔치기할 수 있다
    print(lock_minutes())
