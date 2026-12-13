# 利用者のトークンの失効・一覧・監査記録の試験（U1305）。一時フォルダだけを使う。
# {"責務":{"test_token_revoke":"user_tokens の一覧（list_tokens）と監査付きの失効（revoke_audited）を確かめる"},
#  "処理":["失効したトークンは接続の判定で拒否される","他の利用者のトークンは使えるまま","一覧にトークンの値・ハッシュが含まれない","失効が監査記録に残り、値は記録されない","存在しない識別子の失効はエラー（失敗も記録）"],
#  "引数":{},"戻り値":"なし","副作用":"一時フォルダを使う"}
import os
import tempfile
import unittest

import audit_log
import user_tokens


class TokenRevokeTest(unittest.TestCase):
    # {"責務":{"TokenRevokeTest":"list_tokens と revoke_audited の試験"},"引数":{},"戻り値":{},"副作用":{}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.store = os.path.join(self.tmp.name, "tokens.json")
        self.audit_path = os.path.join(self.tmp.name, "audit.jsonl")
        self.log = audit_log.AuditLog(self.audit_path)

    # {"責務":{"_raw":"ファイルの生の文字列を返す（値が含まれないことの確認用）"},"引数":{"path":"ファイルのパス"},"戻り値":{"text":"中身"},"副作用":{"ファイル":"読むだけ"}}
    def _raw(self, path):
        with open(path, encoding="utf-8") as f:
            return f.read()

    def test_revoked_token_is_rejected_and_others_pass(self):
        alice = user_tokens.issue(self.store, "alice")
        bob = user_tokens.issue(self.store, "bob")
        self.assertEqual(user_tokens.identify_user("Bearer " + alice, self.store), ("alice", "user"))
        user_tokens.revoke_audited(self.store, "alice", self.log, actor="root")
        # 失効したトークンは接続の判定で通らない
        self.assertIsNone(user_tokens.identify_user("Bearer " + alice, self.store))
        self.assertIsNone(user_tokens.identify("Bearer " + alice, self.store))
        # 他の利用者のトークンは変わらず使える
        self.assertEqual(user_tokens.identify("Bearer " + bob, self.store), "bob")

    def test_list_shows_identifiers_and_flags_without_values(self):
        alice = user_tokens.issue(self.store, "alice")
        bob = user_tokens.issue(self.store, "bob", role=user_tokens.ROLE_ADMIN)
        user_tokens.revoke_audited(self.store, "alice", self.log, actor="root")
        rows = user_tokens.list_tokens(self.store)
        self.assertEqual([r["name"] for r in rows], ["alice", "bob"])
        by_name = {r["name"]: r for r in rows}
        self.assertTrue(by_name["alice"]["is_revoked"])
        self.assertIsNotNone(by_name["alice"]["revoked"])
        self.assertIsNotNone(by_name["alice"]["issued"])
        self.assertFalse(by_name["bob"]["is_revoked"])
        self.assertIsNone(by_name["bob"]["revoked"])
        self.assertEqual(by_name["bob"]["role"], "admin")
        # 一覧の中身にトークンの値もハッシュも現れない
        text = repr(rows)
        self.assertNotIn(alice, text)
        self.assertNotIn(bob, text)
        self.assertNotIn(user_tokens.hash_token(alice), text)
        self.assertNotIn(user_tokens.hash_token(bob), text)
        self.assertEqual(set(rows[0]), {"name", "role", "status", "issued", "revoked", "is_revoked"})

    def test_revoke_is_recorded_in_audit_without_token_value(self):
        alice = user_tokens.issue(self.store, "alice")
        user_tokens.revoke_audited(self.store, "alice", self.log, actor="root")
        hits = self.log.search(op="/tokens/revoke/alice")
        self.assertEqual(len(hits), 1)
        self.assertEqual(hits[0]["user"], "root")
        self.assertEqual(hits[0]["result"], "成功")
        raw = self._raw(self.audit_path)
        self.assertNotIn(alice, raw)
        self.assertNotIn(user_tokens.hash_token(alice), raw)
        self.assertTrue(audit_log.verify_chain(self.audit_path)["ok"])

    def test_unknown_name_is_error_and_recorded_as_failure(self):
        user_tokens.issue(self.store, "alice")
        with self.assertRaises(ValueError):
            user_tokens.revoke_audited(self.store, "nobody", self.log, actor="root")
        hits = self.log.search(op="/tokens/revoke/nobody")
        self.assertEqual([h["result"] for h in hits], ["失敗"])
        # 既存の利用者は失効されないまま
        self.assertEqual(user_tokens.load(self.store)["alice"]["status"], "active")

    def test_invalid_name_and_actor_are_rejected_before_change(self):
        alice = user_tokens.issue(self.store, "alice")
        with self.assertRaises(ValueError):
            user_tokens.revoke_audited(self.store, "bad name", self.log, actor="root")
        with self.assertRaises(ValueError):
            user_tokens.revoke_audited(self.store, "alice", self.log, actor="bad actor")
        self.assertEqual(user_tokens.identify("Bearer " + alice, self.store), "alice")
        self.assertEqual(self.log.search(), [])


if __name__ == "__main__":
    unittest.main()
