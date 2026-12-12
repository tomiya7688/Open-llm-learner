# 監査記録のハッシュ連鎖の試験（U701）。
# {"責務":{"test_audit_chain":"audit_log の prev 連鎖・改ざん検出・秘密を含まないこと・学習 op の入口を確かめる"},"引数":{},"戻り値":"なし","副作用":"一時フォルダだけ"}
import json
import os
import tempfile
import unittest

import audit_log


class AuditChainTest(unittest.TestCase):
    # {"責務":{"AuditChainTest":"audit_log の連鎖の試験"},"引数":{},"戻り値":{},"副作用":{}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "audit.jsonl")
        self.log = audit_log.AuditLog(self.path)

    def _fill(self, n=4):
        for i in range(n):
            self.log.append("alice", f"/ops/train{i}", "成功")

    def _lines(self):
        with open(self.path, "rb") as f:
            return f.read().splitlines(keepends=True)

    def _write(self, lines):
        with open(self.path, "wb") as f:
            f.write(b"".join(lines))

    def test_append_and_read_back(self):
        self._fill()
        recs = audit_log.read_records(self.path)
        self.assertEqual([r["op"] for r in recs], [f"/ops/train{i}" for i in range(4)])
        self.assertEqual(recs[0]["prev"], audit_log.GENESIS)
        self.assertEqual(recs[1]["prev"], audit_log._line_hash(self._lines()[0]))
        self.assertEqual(audit_log.verify_chain(self.path), {"ok": True, "count": 4, "bad_line": None, "reason": "連鎖は正しいです"})

    def test_chain_continues_after_reopen(self):
        self._fill(2)
        audit_log.AuditLog(self.path).append("bob", "/package", "失敗")
        self.assertTrue(audit_log.verify_chain(self.path)["ok"])

    def test_modified_line_detected(self):
        self._fill()
        lines = self._lines()
        lines[1] = lines[1].replace("alice".encode(), "carol".encode())
        self._write(lines)
        res = audit_log.verify_chain(self.path)
        self.assertFalse(res["ok"])
        self.assertEqual(res["bad_line"], 3)  # 変えた行の次の行の prev が合わない

    def test_deleted_line_detected(self):
        self._fill()
        lines = self._lines()
        del lines[1]
        self._write(lines)
        res = audit_log.verify_chain(self.path)
        self.assertFalse(res["ok"])
        self.assertEqual(res["bad_line"], 2)

    def test_deleted_first_line_and_garbage_detected(self):
        self._fill()
        self._write(self._lines()[1:])
        self.assertFalse(audit_log.verify_chain(self.path)["ok"])
        self._write([b"not json\n"])
        self.assertFalse(audit_log.verify_chain(self.path)["ok"])

    def test_legacy_lines_before_chain_are_accepted(self):
        legacy = {"time": "2026-01-01T00:00:00Z", "user": "alice", "op": "/package", "result": "成功"}
        self._write([(json.dumps(legacy) + "\n").encode()])
        self.log.append("alice", "/package", "成功")
        self.assertTrue(audit_log.verify_chain(self.path)["ok"])
        self.assertEqual(len(audit_log.read_records(self.path)), 2)

    def test_missing_file_is_ok(self):
        self.assertTrue(audit_log.verify_chain(os.path.join(self.tmp.name, "none"))["ok"])

    def test_no_secrets_or_personal_data(self):
        token = "secret-token-0123456789"
        for op in ("/ops/" + token + "@example.com", "/ops/a b", "/x?token=" + token):
            with self.assertRaises(audit_log.AuditError):
                self.log.append("alice", op, "成功")
        for user in ("taro@example.com", "山田 太郎", token + " "):
            with self.assertRaises(audit_log.AuditError):
                self.log.append(user, "/package", "成功")
        self.log.append("alice", "/ops/train", "開始")
        raw = open(self.path, encoding="utf-8").read()
        self.assertNotIn(token, raw)
        self.assertNotIn("@", raw)
        self.assertEqual(set(json.loads(raw)), {"time", "user", "op", "result", "prev"})

    def test_begin_op_records_start_and_finish(self):
        env = {"OLL_SERVE_AUDIT_LOG": self.path, "OLL_AUDIT_USER": "alice"}
        audit_log.begin_op("train", env)(True)
        audit_log.begin_op("regrowth", env)(False)
        audit_log.begin_op("generate", env)(True)  # 学習系でない op は記録しない
        audit_log.begin_op("train", {})(True)  # 指定が無ければ記録しない
        recs = audit_log.read_records(self.path)
        self.assertEqual([(r["op"], r["result"]) for r in recs],
                         [("/ops/train", "開始"), ("/ops/train", "成功"), ("/ops/regrowth", "開始"), ("/ops/regrowth", "失敗")])
        self.assertEqual({r["user"] for r in recs}, {"alice"})
        self.assertTrue(audit_log.verify_chain(self.path)["ok"])

    def test_begin_op_bad_user_becomes_dash(self):
        audit_log.begin_op("train", {"OLL_SERVE_AUDIT_LOG": self.path, "OLL_AUDIT_USER": "taro@example.com"})(True)
        self.assertEqual({r["user"] for r in audit_log.read_records(self.path)}, {"-"})


if __name__ == "__main__":
    unittest.main()
