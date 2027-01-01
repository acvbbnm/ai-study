"""예제 6의 파이썬판. 실행: pytest ex6_property.py  (pip install pytest hypothesis)"""
from hypothesis import given, strategies as st


def page_count(rows: int) -> int:
    return rows // 25               # 일부러 틀림


@given(st.integers(min_value=0, max_value=999))
def test_all_rows_fit(rows: int) -> None:
    assert page_count(rows) * 25 >= rows
