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
        self.assertEqual(set(rows[0]), {"time", "user", "op", "result", "prev"})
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


class AuditSearchTest(unittest.TestCase):
    # {"責務":{"AuditSearchTest":"監査記録の読み出し・検索（U559）。絞り込みの組み合わせと壊れた行の読み飛ばしを確かめる"},"引数":{},"戻り値":{},"副作用":{"ファイル":"一時フォルダに記録を書く"}}
    ROWS = [
        {"time": "2030-01-01T00:00:00Z", "user": "alice", "op": "/ops/train", "result": "開始"},
        {"time": "2030-01-01T00:00:05Z", "user": "alice", "op": "/ops/train", "result": "成功"},
        {"time": "2030-01-02T00:00:00Z", "user": "bob", "op": "/generate", "result": "成功"},
        {"time": "2030-01-03T00:00:00Z", "user": "bob", "op": "/ops/train", "result": "失敗"},
        {"time": "2030-01-04T00:00:00Z", "user": "alice", "op": "/generate", "result": "期限切れ"},
    ]

    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.path = os.path.join(self.tmp.name, "audit.jsonl")
        with open(self.path, "w", encoding="utf-8") as f:
            f.write("not json at all\n")  # 壊れた行は読み飛ばす
            for r in self.ROWS[:3]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.write('{"time": "2030-01-02T00:00:00Z", "user": "x"}\n')  # 項目が足りない
            f.write('{"time": "bad", "user": "bob", "op": "/a", "result": "成功"}\n')  # 時刻の形が不正
            f.write("[1, 2]\n\n")
            for r in self.ROWS[3:]:
                f.write(json.dumps(r, ensure_ascii=False) + "\n")
            f.write(b"\xff\xfe broken bytes\n".decode("latin-1"))
            f.write('{"time": "2030-01-05T00:00:00Z", "user": "al')  # 途中で切れた末尾

    def _s(self, **kw):
        return audit_log.search_records(self.path, **kw)

    def test_read_skips_broken_lines(self):
        self.assertEqual(audit_log.read_records(self.path), self.ROWS)
        self.assertEqual(audit_log.read_records(os.path.join(self.tmp.name, "none")), [])

    def test_single_filters(self):
        self.assertEqual(len(self._s()), 5)
        self.assertEqual([r["time"][:10] for r in self._s(user="alice")], ["2030-01-01", "2030-01-01", "2030-01-04"])
        self.assertEqual(len(self._s(op="/generate")), 2)
        self.assertEqual(len(self._s(result="成功")), 2)

    def test_combined_filters_are_anded(self):
        self.assertEqual(self._s(user="alice", op="/ops/train", result="成功"), [self.ROWS[1]])
        self.assertEqual(self._s(user="bob", result="期限切れ"), [])
        self.assertEqual(self._s(user="alice", result="期限切れ", op="/generate"), [self.ROWS[4]])

    def test_period_bounds_are_inclusive(self):
        self.assertEqual(self._s(since="2030-01-02T00:00:00Z", until="2030-01-03T00:00:00Z"), self.ROWS[2:4])
        self.assertEqual(self._s(since="2030-01-04T00:00:01Z"), [])
        self.assertEqual(self._s(until="2030-01-01T00:00:00Z"), [self.ROWS[0]])
        self.assertEqual(self._s(since="2030-01-02T00:00:00Z", until="2030-01-03T00:00:00Z", user="bob", result="失敗"), [self.ROWS[3]])

    def test_limit_returns_newest(self):
        self.assertEqual(self._s(limit=2), self.ROWS[3:])
        self.assertEqual(self._s(user="alice", limit=1), [self.ROWS[4]])

    def test_bad_conditions_rejected(self):
        for kw in ({"result": "不明"}, {"since": "2030-01-01"}, {"until": 5}, {"user": 3}, {"limit": 0}, {"limit": 1001},
                   {"limit": True}, {"limit": "5"}, {"since": "2030-01-03T00:00:00Z", "until": "2030-01-02T00:00:00Z"}):
            with self.assertRaises(audit_log.AuditError, msg=str(kw)):
                self._s(**kw)

    def test_append_accepts_expired_result_and_search_finds_it(self):
        log = audit_log.AuditLog(os.path.join(self.tmp.name, "new.jsonl"))
        log.append("alice", "/generate", "期限切れ")
        self.assertEqual([r["result"] for r in log.search(result="期限切れ")], ["期限切れ"])
        with self.assertRaises(audit_log.AuditError):
            log.append("alice", "/generate", "未知")


class ExpiryAndSearchServeTest(unittest.TestCase):
    # {"責務":{"ExpiryAndSearchServeTest":"期限切れの 401 と監査の「期限切れ」、/audit/search の認証つき検索（U559・U560）を配信越しに確かめる"},"引数":{},"戻り値":{},"副作用":{"通信":"127.0.0.1 の一時ポート"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        data = os.path.join(self.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abababab" * 20)
        self.model = os.path.join(self.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": self.model, "order": 3})
        self.path = os.path.join(self.tmp.name, "audit.jsonl")
        expiry = {"alice": "2000-01-01T00:00:00Z", "bob": "2999-01-01T00:00:00Z"}  # alice は過去・bob は遠い未来
        srv = serve_main.build_server("ngram", self.model, token={"alice": A, "bob": B}, audit=audit_log.AuditLog(self.path), expiry=expiry)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(t.join, 5)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.base = f"http://127.0.0.1:{srv.server_address[1]}"

    def _post(self, path, auth=None, body=None):
        data = json.dumps(body if body is not None else {"model_dir": self.model, "prompt": "ab", "max_new_tokens": 3}).encode()
        req = urllib.request.Request(self.base + path, data=data, method="POST", headers={"Content-Type": "application/json"})
        if auth:
            req.add_header("Authorization", auth)
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                raw = r.read()
                return r.status, (json.loads(raw) if path.startswith("/audit/") else {})  # /generate は複数行の応答
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")

    def test_expired_token_is_401_and_audited(self):
        self.assertEqual(self._post("/generate", "Bearer " + A)[0], 401)
        self.assertEqual(self._post("/generate", "Bearer " + B)[0], 200)  # 期限内は通る
        rows = [json.loads(x) for x in open(self.path, encoding="utf-8").read().splitlines()]
        self.assertEqual([(r["user"], r["op"], r["result"]) for r in rows],
                         [("alice", "/generate", "期限切れ"), ("bob", "/generate", "開始"), ("bob", "/generate", "成功")])
        self.assertNotIn(A, open(self.path, encoding="utf-8").read())

    def test_search_requires_auth_and_filters(self):
        self.assertEqual(self._post("/audit/search", None, {})[0], 401)
        self.assertEqual(self._post("/audit/search", "Bearer " + A, {})[0], 401)  # 期限切れの利用者は読めない
        self._post("/generate", "Bearer " + B)
        status, doc = self._post("/audit/search", "Bearer " + B, {"user": "bob", "result": "成功"})
        self.assertEqual(status, 200)
        self.assertEqual([(r["user"], r["result"]) for r in doc["records"]], [("bob", "成功")])
        status, doc = self._post("/audit/search", "Bearer " + B, {"result": "期限切れ"})
        self.assertEqual(doc["records"], [])  # 表のトークンは user。alice の期限切れの記録は見えない（U832）
        self.assertEqual(self._post("/audit/search", "Bearer " + B, {"user": "alice"})[0], 403)
        self.assertEqual(self._post("/audit/search", "Bearer " + B, {"result": "不明"})[0], 400)
        self.assertEqual(self._post("/audit/search", "Bearer " + B, {"password": "x"})[0], 400)
        self.assertEqual(self._post("/audit/search", "Bearer " + B, {"since": "2030-01-01"})[0], 400)


if __name__ == "__main__":
    unittest.main()
