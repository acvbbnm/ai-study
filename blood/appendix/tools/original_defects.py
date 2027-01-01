"""원본(공개 62aa78a)에서 본 동작을 그대로 불러 확인한다. 쓰기: original_defects.py 원본폴더"""
import json, sqlite3, sys
sys.path.insert(0, sys.argv[1])
from casestrata.core import report
from casestrata.core.parsers.cloud_more import ual_detail
base = dict(action="acquired", target="kape", at="2026-12-04T09:00:00+09:00", handed_by="김", received_by="이")
def custody(**k):
    try: return report.custody_checked({**base, **k})
    except Exception as e: return f"{type(e).__name__}: {e}"
print("1. 넘긴 사람이 null  ->", custody(handed_by=None, received_by=None, target=None))
print("2. 해가 1년보다 앞   ->", custody(at="0001-01-01T00:00:00+09:00"))
print("3. 항목 목록이 null  ->", ual_detail({"Operation": "MailItemsAccessed", "OperationCount": 7, "Folders": [{"Path": "Inbox", "FolderItems": None}]}))
# 4. 진짜 save_section에 ws01/alice를 본 검사를 근거로 srv02/bob의 "흔적 없음"을 적는다
db = sqlite3.connect(":memory:", isolation_level=None)
db.execute("CREATE TABLE inv_expectation_runs (run_id INTEGER PRIMARY KEY, params_json TEXT, result TEXT)")
db.execute("CREATE TABLE report_sections (template_id, section_id, version, title, body, negative_claims_json, origin, author, created_at)")
db.execute("INSERT INTO inv_expectation_runs VALUES (1, ?, 'absent')", (json.dumps({"host": "ws01", "account": "alice"}),))
section = next(s["id"] for s in report.template("kisa")["sections"] if s["id"] != report.LOCKED)
body = "srv02에서 bob 계정의 로그온 흔적이 발견되지 않았다."
version = report.save_section(db, "kisa", section, body, origin="ai", author="ai", negative_claims=[1])
left = report.checklist({"sections": [{"id": section, "title": "", "body": body, "negative_claims": [1]}]})
print(f"4. 다른 호스트의 검사를 근거로 쓴 '흔적 없음' -> 저장됨(판 {version}), 봉인 전 점검 목록 {left}")
