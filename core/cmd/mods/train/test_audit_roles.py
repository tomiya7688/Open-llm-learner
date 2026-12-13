# 利用者ごとの role（admin・user）による監査検索の権限分け（U832）を確かめる試験。
# {"責務":{"test_audit_roles":"user_tokens の role と、配信の /audit/search の絞り込み（admin は全件、user は自分だけ、他人の指定は 403）を確かめる"},
#  "処理":["admin は全件、user は自分の名前の記録だけ","user が他人の名前を指定したら 403","role の無い既存のトークン（保存形式・表のトークン）は user","不正な role は発行・読込みとも拒否"],
#  "引数":{},"戻り値":{},"副作用":"一時フォルダと 127.0.0.1 の一時ポート"}
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

import audit_log
import ngram
import serve_main
import user_tokens

TABLE = "table-token-0123456789"  # OLL_SERVE_TOKENS 相当の表のトークン（role を持たない）


# {"責務":{"_strip_role":"保存先の利用者から role の項目を消す（role の無い既存の形を作る）"},"引数":{"path":"保存先","name":"利用者名"},"戻り値":"なし","副作用":{"ファイル":"保存先を書き換える"}}
def _strip_role(path, name):
    with open(path, encoding="utf-8") as f:
        doc = json.load(f)
    del doc["users"][name]["role"]
    with open(path, "w", encoding="utf-8") as f:
        json.dump(doc, f)


class UserRoleStoreTest(unittest.TestCase):
    # {"責務":{"UserRoleStoreTest":"user_tokens の role の保存・読込み・既定値の試験（U832）"},"引数":{},"戻り値":{},"副作用":{}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = os.path.join(self.tmp.name, "store.json")

    def test_default_role_is_user_and_admin_is_stored(self):
        user_tokens.issue(self.store, "alice")
        user_tokens.issue(self.store, "root", role="admin")
        users = user_tokens.load(self.store)
        self.assertEqual(users["alice"]["role"], "user")
        self.assertEqual(users["root"]["role"], "admin")

    def test_identify_user_returns_name_and_role(self):
        alice = user_tokens.issue(self.store, "alice")
        root = user_tokens.issue(self.store, "root", role="admin")
        self.assertEqual(user_tokens.identify_user("Bearer " + alice, self.store), ("alice", "user"))
        self.assertEqual(user_tokens.identify_user("Bearer " + root, self.store), ("root", "admin"))
        self.assertIsNone(user_tokens.identify_user("Bearer wrong-token-0123456789", self.store))
        self.assertEqual(user_tokens.identify("Bearer " + root, self.store), "root")

    def test_invalid_role_is_rejected_and_not_written(self):
        with self.assertRaises(ValueError):
            user_tokens.issue(self.store, "alice", role="superuser")
        self.assertFalse(os.path.exists(self.store))

    def test_invalid_role_in_file_is_rejected_on_load(self):
        user_tokens.issue(self.store, "alice")
        with open(self.store, encoding="utf-8") as f:
            doc = json.load(f)
        doc["users"]["alice"]["role"] = "superuser"
        with open(self.store, "w", encoding="utf-8") as f:
            json.dump(doc, f)
        with self.assertRaises(ValueError):
            user_tokens.load(self.store)
        self.assertIsNone(user_tokens.identify_user("Bearer " + "x" * 20, self.store))

    def test_legacy_record_without_role_is_user(self):
        alice = user_tokens.issue(self.store, "alice")
        _strip_role(self.store, "alice")
        self.assertNotIn("role", user_tokens.load(self.store)["alice"])
        self.assertEqual(user_tokens.identify_user("Bearer " + alice, self.store), ("alice", "user"))


class AuditSearchRoleServeTest(unittest.TestCase):
    # {"責務":{"AuditSearchRoleServeTest":"配信越しに、role ごとの /audit/search の絞り込みと 403 を確かめる（U832）"},"引数":{},"戻り値":{},"副作用":{"通信":"127.0.0.1 の一時ポート"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        data = os.path.join(self.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abababab" * 20)
        self.model = os.path.join(self.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": self.model, "order": 3})
        self.store = os.path.join(self.tmp.name, "store.json")
        self.path = os.path.join(self.tmp.name, "audit.jsonl")
        self.root = user_tokens.issue(self.store, "root", role="admin")
        self.alice = user_tokens.issue(self.store, "alice")
        self.carol = user_tokens.issue(self.store, "carol")
        _strip_role(self.store, "carol")  # role の無い既存のトークン
        log = audit_log.AuditLog(self.path)
        for name in ("alice", "bob", "carol", "root"):
            log.append(name, "/generate", "成功")
        srv = serve_main.build_server("ngram", self.model, token={"tbl": TABLE}, audit=log, token_store=self.store)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(t.join, 5)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        self.base = f"http://127.0.0.1:{srv.server_address[1]}"

    # {"責務":{"_search":"/audit/search に条件を送り、状態と応答の辞書を返す"},"引数":{"token":"Bearer の値","body":"条件の辞書"},"戻り値":{"status":"HTTP の状態","doc":"応答の辞書"}}
    def _search(self, token, body):
        req = urllib.request.Request(self.base + "/audit/search", data=json.dumps(body).encode(), method="POST",
                                     headers={"Content-Type": "application/json", "Authorization": "Bearer " + token})
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, json.loads(r.read())
        except urllib.error.HTTPError as e:
            return e.code, json.loads(e.read() or b"{}")

    def test_admin_sees_all_records(self):
        status, doc = self._search(self.root, {})
        self.assertEqual(status, 200)
        self.assertEqual(sorted(r["user"] for r in doc["records"]), ["alice", "bob", "carol", "root"])

    def test_admin_may_filter_by_any_user(self):
        status, doc = self._search(self.root, {"user": "bob"})
        self.assertEqual(status, 200)
        self.assertEqual([r["user"] for r in doc["records"]], ["bob"])

    def test_user_without_condition_sees_only_own(self):
        status, doc = self._search(self.alice, {})
        self.assertEqual(status, 200)
        self.assertEqual([r["user"] for r in doc["records"]], ["alice"])

    def test_user_may_name_self(self):
        status, doc = self._search(self.alice, {"user": "alice", "result": "成功"})
        self.assertEqual(status, 200)
        self.assertEqual([r["user"] for r in doc["records"]], ["alice"])

    def test_user_naming_other_is_403(self):
        status, doc = self._search(self.alice, {"user": "bob"})
        self.assertEqual(status, 403)
        self.assertIn("error", doc)
        self.assertEqual(self._search(self.alice, {"user": "bob", "result": "成功"})[0], 403)

    def test_legacy_token_without_role_is_user(self):
        status, doc = self._search(self.carol, {})
        self.assertEqual([r["user"] for r in doc["records"]], ["carol"])
        self.assertEqual(self._search(self.carol, {"user": "root"})[0], 403)

    def test_table_token_is_user(self):
        status, doc = self._search(TABLE, {})
        self.assertEqual(status, 200)
        self.assertEqual(doc["records"], [])  # 表の名前 tbl の記録は無い
        self.assertEqual(self._search(TABLE, {"user": "alice"})[0], 403)

    def test_unknown_token_is_401(self):
        self.assertEqual(self._search("wrong-token-0123456789", {})[0], 401)


if __name__ == "__main__":
    unittest.main()
