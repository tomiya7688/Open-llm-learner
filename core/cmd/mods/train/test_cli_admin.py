# cli_admin（監査の確認・トークンの検査。U567）の試験。
import contextlib
import io
import json
import os
import tempfile
import unittest

import audit_log
import cli_admin
import serve_main

SECRET = "SECRETSECRET123456"  # 出力に現れてはならないトークンの値


# {"責務":{"run":"引数を渡して cli_admin.run（か serve_main.main）を呼び、終了コードと標準出力・標準エラーを返す"}}
def run(argv, via_main=False, now=None):
    out, err = io.StringIO(), io.StringIO()
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            code = serve_main.main(argv) if via_main else cli_admin.run(argv, now)
        except SystemExit as exc:
            code = exc.code
    return code, out.getvalue(), err.getvalue()


# {"責務":{"CliAdminTest":"監査の確認・トークンの検査・不正引数の拒否の試験"}}
class CliAdminTest(unittest.TestCase):
    def setUp(self):
        self.d = tempfile.mkdtemp()
        self.audit = os.path.join(self.d, "audit.jsonl")
        log = audit_log.AuditLog(self.audit)
        log.append("alice", "/ops/train", "成功")
        log.append("bob", "/package", "失敗")
        log.append("alice", "/package", "期限切れ")
        self.tok = os.path.join(self.d, "tokens.txt")
        with open(self.tok, "w", encoding="utf-8") as f:
            f.write(f"alice={SECRET}@exp:2000-01-01T00:00:00Z\nbob={SECRET}XYZ\ncarol={SECRET}ABC@exp:2999-01-01T00:00:00Z\n")

    def test_audit_query_filters(self):
        code, out, _ = run(["--audit-query", "--audit-file", self.audit, "--user", "alice"], via_main=True)
        self.assertEqual(code, 0)
        rows = [json.loads(l) for l in out.splitlines()]
        self.assertEqual([r["op"] for r in rows], ["/ops/train", "/package"])
        self.assertEqual(set(rows[0]), {"time", "user", "op", "result"})

    def test_audit_query_limit_and_env(self):
        os.environ[cli_admin.AUDIT_ENV] = self.audit
        try:
            code, out, _ = run(["--audit-query", "--limit", "1"])
        finally:
            del os.environ[cli_admin.AUDIT_ENV]
        self.assertEqual(code, 0)
        self.assertEqual(len(out.splitlines()), 1)

    def test_check_tokens_hides_value_and_shows_expiry(self):
        code, out, err = run(["--check-tokens", "--tokens-file", self.tok], via_main=True, now="2026-01-01T00:00:00Z")
        self.assertEqual(code, 0)
        self.assertNotIn(SECRET, out + err)
        rows = {json.loads(l)["name"]: json.loads(l) for l in out.splitlines()}
        self.assertEqual(rows["alice"]["status"], "期限切れ")
        self.assertEqual(rows["alice"]["expiry"], "2000-01-01T00:00:00Z")
        self.assertEqual(rows["bob"]["status"], "有効")
        self.assertIsNone(rows["bob"]["expiry"])
        self.assertEqual(rows["carol"]["status"], "有効")

    def test_bad_arguments_rejected_with_2(self):
        cases = [
            ["--audit-query", "--audit-file", self.audit, "--since", "2026/01/01"],
            ["--audit-query", "--audit-file", self.audit, "--until", "bad"],
            ["--audit-query", "--audit-file", self.audit, "--limit", "0"],
            ["--audit-query", "--audit-file", self.audit, "--limit", "-3"],
            ["--audit-query", "--audit-file", self.audit, "--limit", "1001"],
            ["--audit-query", "--audit-file", self.audit, "--limit", "abc"],
            ["--audit-query", "--audit-file", self.audit, "--result", "不明"],
            ["--audit-query", "--audit-file", os.path.join(self.d, "none.jsonl")],
            ["--check-tokens", "--tokens-file", os.path.join(self.d, "none.txt")],
            ["--check-tokens"],
            ["--audit-query", "--check-tokens"],
        ]
        for argv in cases:
            if argv == ["--check-tokens"] and cli_admin.tokens.FILE_ENV in os.environ:
                continue
            code, out, err = run(argv)
            self.assertEqual(code, 2, argv)
            self.assertEqual(out, "", argv)
            self.assertTrue(err.strip(), argv)

    def test_bad_token_file_does_not_leak_value(self):
        with open(self.tok, "w", encoding="utf-8") as f:
            f.write(f"alice={SECRET}@exp:bad\n")
        code, out, err = run(["--check-tokens", "--tokens-file", self.tok])
        self.assertEqual(code, 2)
        self.assertNotIn(SECRET, out + err)


if __name__ == "__main__":
    unittest.main()
