# 利用者ごとのトークン（ハッシュ保存）と配信の認証の試験（U700）。127.0.0.1 の一時ポートだけを使う。
# {"責務":{"test_user_tokens":"user_tokens と serve_main の接続を確かめる"},"処理":["有効が通る","失効・未登録は 401","保存が平文でない","既存の単一トークンの互換"],"引数":{},"戻り値":"なし","副作用":"一時フォルダと一時ポート"}
import json
import os
import stat
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

import ngram
import serve_main
import user_tokens

OLD = "legacy-token-0123456789"


class UserTokensTest(unittest.TestCase):
    # {"責務":{"UserTokensTest":"user_tokens の保存と配信の認証の試験"},"引数":{},"戻り値":{},"副作用":{}}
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

    def setUp(self):
        self.store = os.path.join(self.tmp.name, f"{self.id()}.json")

    # {"責務":{"_start":"サーバーを別スレッドで起動し POST 先を返す"},"引数":{"token":"従来のトークン（無ければ None）"},"戻り値":{"url":"POST 先"},"副作用":{"スレッド":"終了時に止める"}}
    def _start(self, token=None):
        srv = serve_main.build_server("ngram", self.model, token=token, token_store=self.store)
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(t.join, 5)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return f"http://127.0.0.1:{srv.server_address[1]}/generate"

    # {"責務":{"_post":"POST して状態コードを返す"},"引数":{"url":"宛先","token":"Bearer の値か None"},"戻り値":{"code":"HTTP の状態"}}
    def _post(self, url, token=None):
        headers = {"Content-Type": "application/json"}
        if token is not None:
            headers["Authorization"] = "Bearer " + token
        body = json.dumps({"model_dir": self.model, "prompt": "ab", "max_new_tokens": 3}).encode()
        try:
            with urllib.request.urlopen(urllib.request.Request(url, data=body, method="POST", headers=headers), timeout=10) as r:
                return r.status
        except urllib.error.HTTPError as exc:
            return exc.code

    def test_active_token_passes(self):
        alice = user_tokens.issue(self.store, "alice")
        bob = user_tokens.issue(self.store, "bob")
        url = self._start()
        self.assertEqual(self._post(url, alice), 200)
        self.assertEqual(self._post(url, bob), 200)
        self.assertEqual(user_tokens.identify("Bearer " + alice, self.store), "alice")

    def test_revoked_token_is_401(self):
        alice = user_tokens.issue(self.store, "alice")
        bob = user_tokens.issue(self.store, "bob")
        url = self._start()
        self.assertEqual(self._post(url, alice), 200)
        user_tokens.revoke(self.store, "alice")  # 再起動なしで直ちに効く
        self.assertEqual(self._post(url, alice), 401)
        self.assertEqual(self._post(url, bob), 200)
        self.assertEqual(user_tokens.load(self.store)["alice"]["status"], "revoked")
        self.assertIsNotNone(user_tokens.load(self.store)["alice"]["revoked"])

    def test_unregistered_or_missing_is_401(self):
        user_tokens.issue(self.store, "alice")
        url = self._start()
        self.assertEqual(self._post(url, "never-issued-token-0123456789"), 401)
        self.assertEqual(self._post(url, None), 401)

    def test_store_is_not_plaintext(self):
        token = user_tokens.issue(self.store, "alice")
        raw = open(self.store, encoding="utf-8").read()
        self.assertNotIn(token, raw)
        self.assertIn(user_tokens.hash_token(token), raw)
        self.assertEqual(stat.S_IMODE(os.stat(self.store).st_mode), 0o600)

    def test_reissue_rules(self):
        user_tokens.issue(self.store, "alice")
        with self.assertRaises(ValueError):
            user_tokens.issue(self.store, "alice")  # 有効なまま二重に発行しない
        user_tokens.revoke(self.store, "alice")
        again = user_tokens.issue(self.store, "alice")
        self.assertEqual(user_tokens.identify("Bearer " + again, self.store), "alice")
        with self.assertRaises(ValueError):
            user_tokens.revoke(self.store, "nobody")
        with self.assertRaises(ValueError):
            user_tokens.issue(self.store, "bad name")

    def test_broken_store_denies(self):
        with open(self.store, "w") as f:
            f.write("{broken")
        self.assertIsNone(user_tokens.identify("Bearer x" * 4, self.store))

    def test_legacy_single_token_still_works_with_store(self):
        alice = user_tokens.issue(self.store, "alice")
        url = self._start(token=OLD)
        self.assertEqual(self._post(url, OLD), 200)
        self.assertEqual(self._post(url, alice), 200)
        self.assertEqual(self._post(url, "wrong-token-0123456789"), 401)

    def test_remote_bind_needs_an_active_user(self):
        with self.assertRaises(ValueError):
            serve_main.check_bind("0.0.0.0", True, None, self.store)
        user_tokens.issue(self.store, "alice")
        serve_main.check_bind("0.0.0.0", True, None, self.store)


if __name__ == "__main__":
    unittest.main()
