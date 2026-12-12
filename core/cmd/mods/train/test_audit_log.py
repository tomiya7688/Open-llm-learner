# 追記のみの監査記録と、配信への接続の試験（U544）。127.0.0.1 の一時ポートだけを使う。
# {"責務":{"test_audit_log":"audit_log.py の追記と、serve_main の利用者ごとの認証・監査の接続を確かめる"},
#  "処理":["行の形・追記のみ・書けない時の失敗","利用者ごとの認証と記録の中身（トークン・絶対パスが無い）","監査を書けない時は操作を実行しない"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダと一時ポートを使う"}
import json
import os
import stat
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

import audit_log
import ngram
import serve_main

A = "alice-token-0123456789"
B = "bob-token-0123456789ab"


class AuditLogTest(unittest.TestCase):
    # {"責務":{"AuditLogTest":"AuditLog 単体の試験"},"引数":{},"戻り値":{},"副作用":{}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "audit.jsonl")

    def _lines(self):
        with open(self.path, encoding="utf-8") as f:
            return [json.loads(x) for x in f.read().splitlines()]

    def test_append_only_and_shape(self):
        log = audit_log.AuditLog(self.path)
        log.append("alice", "/ops/train", "成功")
        first = open(self.path, "rb").read()
        log.append("bob", "/package", "失敗")
        self.assertTrue(open(self.path, "rb").read().startswith(first))  # 既存の行は変わらない
        rows = self._lines()
        self.assertEqual([r["user"] for r in rows], ["alice", "bob"])
        self.assertEqual(set(rows[0]), {"time", "user", "op", "result"})
        self.assertRegex(rows[0]["time"], r"^\d{4}-\d\d-\d\dT\d\d:\d\d:\d\dZ$")

    def test_existing_content_is_kept_on_reopen(self):
        audit_log.AuditLog(self.path).append("alice", "/package", "成功")
        audit_log.AuditLog(self.path).append("alice", "/package", "成功")
        self.assertEqual(len(self._lines()), 2)

    def test_file_mode_is_private(self):
        audit_log.AuditLog(self.path)
        self.assertEqual(stat.S_IMODE(os.stat(self.path).st_mode) & 0o077, 0)

    def test_bad_fields_rejected(self):
        log = audit_log.AuditLog(self.path)
        for args in (("alice", "/x", "不明"), ("a b", "/x", "成功"), ("alice", "x", "成功"), ("alice", "/x\ny", "成功"), (None, "/x", "成功")):
            with self.assertRaises(audit_log.AuditError):
                log.append(*args)
        self.assertEqual(open(self.path, "rb").read(), b"")

    def test_unwritable_raises(self):
        with self.assertRaises(audit_log.AuditError):
            audit_log.AuditLog(os.path.join(self.tmp.name, "no-dir", "a.jsonl"))
        log = audit_log.AuditLog(self.path)
        os.remove(self.path)
        os.mkdir(self.path)  # ファイルの場所がフォルダになり、書けない
        with self.assertRaises(audit_log.AuditError):
            log.append("alice", "/package", "成功")

    def test_audit_op_name_narrows_input(self):
        f = serve_main.audit_op_name
        self.assertEqual(f("/ops/train?x=1"), "/ops/train")
        self.assertEqual(f("/ops/stop"), "/ops/stop")
        self.assertEqual(f("/ops/secret_op"), "/ops/?")
        self.assertEqual(f("/package/extra?a=b"), "/package")
        self.assertEqual(f("/generate"), "/generate")
        self.assertEqual(f("//etc/passwd"), "/etc")
        self.assertEqual(f("/a b"), "/?")


class ServeAuditTest(unittest.TestCase):
    # {"責務":{"ServeAuditTest":"配信への接続の試験"},"処理":["利用者ごとの認証","記録の中身","監査を書けない時の 503"],"引数":{},"戻り値":{},"副作用":{}}
    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abababab" * 20)
        cls.model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": cls.model, "order": 3})

    @classmethod
    def tearDownClass(cls):
        cls.tmp.cleanup()

    def _serve(self, audit):
        srv = serve_main.build_server("ngram", self.model, token={"alice": A, "bob": B}, audit=audit)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(t.join, 5)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return f"http://127.0.0.1:{srv.server_address[1]}"

    def _post(self, url, auth=None, body=None):
        data = json.dumps(body if body is not None else {"model_dir": self.model, "prompt": "ab", "max_new_tokens": 3}).encode()
        req = urllib.request.Request(url, data=data, method="POST", headers={"Content-Type": "application/json"})
        if auth:
            req.add_header("Authorization", auth)
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status
        except urllib.error.HTTPError as e:
            return e.code

    def test_per_user_tokens_and_audit_rows(self):
        path = os.path.join(self.tmp.name, "a1.jsonl")
        base = self._serve(audit_log.AuditLog(path))
        self.assertEqual(self._post(base + "/generate", "Bearer " + A), 200)
        self.assertEqual(self._post(base + "/generate", "Bearer " + B), 200)
        self.assertEqual(self._post(base + "/generate"), 401)
        self.assertEqual(self._post(base + "/generate", "Bearer wrong-token-0123456789"), 401)
        self.assertEqual(self._post(base + "/ops/train", "Bearer " + A, {"x": 1}), 400)  # 入力の誤りは失敗として残る
        rows = [json.loads(x) for x in open(path, encoding="utf-8").read().splitlines()]
        # 利用者×操作ごとに集めて比べる（行の並びの偶然に依らない）。応答を受けた時点で行が存在することも確かめる
        by_key = {}
        for r in rows:
            by_key.setdefault((r["user"], r["op"]), []).append(r["result"])
        self.assertEqual(by_key, {("alice", "/generate"): ["開始", "成功"], ("bob", "/generate"): ["開始", "成功"],
                                  ("alice", "/ops/train"): ["開始", "失敗"]})
        self.assertEqual(len(rows), 6)  # 401 の要求は記録されない
        text = open(path, encoding="utf-8").read()
        for secret in (A, B, self.tmp.name, self.model):
            self.assertNotIn(secret, text)

    def test_unwritable_audit_blocks_the_operation(self):
        path = os.path.join(self.tmp.name, "a2.jsonl")
        log = audit_log.AuditLog(path)
        base = self._serve(log)
        self.assertEqual(self._post(base + "/generate", "Bearer " + A), 200)
        self.assertEqual([r["result"] for r in map(json.loads, open(path, encoding="utf-8"))], ["開始", "成功"])  # 応答の前に書かれている
        os.remove(path)
        os.mkdir(path)
        self.addCleanup(lambda: os.path.isdir(path) and os.rmdir(path))
        self.assertEqual(self._post(base + "/generate", "Bearer " + A), 503)

    def test_without_audit_behaves_as_before(self):
        base = self._serve(None)
        self.assertEqual(self._post(base + "/generate", "Bearer " + B), 200)
        self.assertEqual(self._post(base + "/generate", "Bearer nope-nope-nope-nope"), 401)

    def test_single_string_token_still_works(self):
        path = os.path.join(self.tmp.name, "a3.jsonl")
        srv = serve_main.build_server("ngram", self.model, token=A, audit=audit_log.AuditLog(path))
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(t.join, 5)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        url = f"http://127.0.0.1:{srv.server_address[1]}/generate"
        self.assertEqual(self._post(url, "Bearer " + A), 200)
        self.assertEqual(json.loads(open(path, encoding="utf-8").readline())["user"], "default")


if __name__ == "__main__":
    unittest.main()
