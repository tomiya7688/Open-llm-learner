# 監査閲覧（audit_view）の試験（U1302）。一時フォルダだけを使い、ネットワークは使わない。
# {"責務":{"test_audit_view":"view_audit が期間・利用者・操作で正しく絞り、記録を書き換えないことを確かめる"},
#  "処理":["期間の境界（since・until は含む）","利用者での絞り込み","操作での絞り込み","呼ぶ前後で audit.jsonl のバイト列が同じ","絞り込みが空の時は空の一覧"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う"}
import json
import os
import tempfile
import unittest

import audit_log
import audit_view

# 試験用の記録。時刻・利用者・操作だけを持つ（既存の読み出しが受ける形）
ROWS = [
    {"time": "2026-01-01T00:00:00Z", "user": "alice", "op": "/ops/train", "result": "開始"},
    {"time": "2026-01-01T00:00:01Z", "user": "alice", "op": "/ops/train", "result": "成功"},
    {"time": "2026-01-02T12:00:00Z", "user": "bob", "op": "/package", "result": "開始"},
    {"time": "2026-01-03T00:00:00Z", "user": "bob", "op": "/ops/distill", "result": "失敗"},
    {"time": "2026-01-04T00:00:00Z", "user": "alice", "op": "/package", "result": "成功"},
]


class AuditViewTest(unittest.TestCase):
    # {"責務":{"AuditViewTest":"audit_view.view_audit の単体の試験"},"引数":{},"戻り値":{},"副作用":{}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "audit.jsonl")
        with open(self.path, "w", encoding="utf-8") as f:
            for row in ROWS:
                f.write(json.dumps(row, ensure_ascii=False) + "\n")

    def _times(self, records):
        # 戻り値の時刻だけを取り出す
        return [r["time"] for r in records]

    def test_period_boundaries_are_inclusive(self):
        # since と until の時刻そのものの記録は含み、外側は含まない
        got = audit_view.view_audit(self.path, since="2026-01-01T00:00:01Z", until="2026-01-03T00:00:00Z")
        self.assertEqual(self._times(got), [
            "2026-01-01T00:00:01Z", "2026-01-02T12:00:00Z", "2026-01-03T00:00:00Z"])

    def test_since_only_and_until_only(self):
        self.assertEqual(len(audit_view.view_audit(self.path, since="2026-01-04T00:00:00Z")), 1)
        self.assertEqual(len(audit_view.view_audit(self.path, until="2026-01-01T00:00:00Z")), 1)

    def test_filter_by_user(self):
        got = audit_view.view_audit(self.path, user="bob")
        self.assertEqual([r["user"] for r in got], ["bob", "bob"])
        self.assertEqual(len(audit_view.view_audit(self.path, user="alice")), 3)

    def test_filter_by_op_is_exact(self):
        got = audit_view.view_audit(self.path, op="/ops/train")
        self.assertEqual([r["result"] for r in got], ["開始", "成功"])
        # 完全一致なので、接頭辞だけの一致は含まない
        self.assertEqual(audit_view.view_audit(self.path, op="/ops"), [])

    def test_combined_conditions_are_and(self):
        got = audit_view.view_audit(self.path, user="alice", op="/package")
        self.assertEqual(self._times(got), ["2026-01-04T00:00:00Z"])

    def test_empty_result_returns_empty_list(self):
        # 条件に合う物が無い時は例外でなく空の一覧
        self.assertEqual(audit_view.view_audit(self.path, user="nobody"), [])
        self.assertEqual(audit_view.view_audit(self.path, since="2030-01-01T00:00:00Z"), [])

    def test_missing_file_returns_empty_list(self):
        missing = os.path.join(self.tmp.name, "none.jsonl")
        self.assertEqual(audit_view.view_audit(missing), [])

    def test_view_does_not_rewrite_the_log(self):
        # 閲覧の前後で、記録ファイルのバイト列が同じ
        with open(self.path, "rb") as f:
            before = f.read()
        audit_view.view_audit(self.path)
        audit_view.view_audit(self.path, user="bob", op="/package", since="2026-01-01T00:00:00Z", until="2026-01-05T00:00:00Z")
        audit_view.view_audit(self.path, user="nobody")
        with open(self.path, "rb") as f:
            after = f.read()
        self.assertEqual(before, after)

    def test_invalid_range_raises(self):
        # since が until より後は、既存の検索と同じく AuditError
        with self.assertRaises(audit_log.AuditError):
            audit_view.view_audit(self.path, since="2026-01-05T00:00:00Z", until="2026-01-01T00:00:00Z")

    def test_view_api_has_no_write_options(self):
        # 閲覧の関数は、書き換え・削除の操作を引数に持たない
        import inspect
        names = set(inspect.signature(audit_view.view_audit).parameters)
        self.assertEqual(names, {"path", "since", "until", "user", "op", "limit"})


if __name__ == "__main__":
    unittest.main()
