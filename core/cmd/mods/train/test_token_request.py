# 要求の token（model_fetch_op の任意キー）の試験（U942 の補完）。
# 偽の Hugging Face（ループバックの http.server）に対して、要求の token の利用・HF_TOKEN への後退・非文字列の拒否・エラー文の伏せを確かめる。実際の huggingface.co には接続しない。
# {"責務":{"module":"model_fetch_op が要求の token を使い、無ければ HF_TOKEN を使い、非文字列を拒否し、エラー文に token を残さないこと"}}
import os
import tempfile
import threading
import unittest
from http.server import HTTPServer
from unittest import mock

import model_fetch
from test_token_once import FILES, TOKEN, _FakeHF


class TokenRequestTest(unittest.TestCase):
    # {"責務":{"TokenRequestTest":"要求の token の利用・保存なし・HF_TOKEN への後退・非文字列の拒否・エラー文の伏せを確かめる（U942 の補完）"}}
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.server = HTTPServer(("127.0.0.1", 0), _FakeHF)
        self.server.mode = "ok"
        self.server.seen_auth = []
        self.base = f"http://127.0.0.1:{self.server.server_address[1]}"
        self.thread = threading.Thread(target=self.server.serve_forever, daemon=True)
        self.thread.start()
        self._saved_env = {k: os.environ.get(k) for k in ("HF_TOKEN",)}
        os.environ.pop("HF_TOKEN", None)

    def tearDown(self):
        self.server.shutdown()
        self.server.server_close()
        self.thread.join(timeout=5)
        for k, v in self._saved_env.items():
            if v is None:
                os.environ.pop(k, None)
            else:
                os.environ[k] = v
        self.tmp.cleanup()

    def _req(self, name, **extra):
        # 処理：偽の HF に向ける要求を作る。out は試験ごとに別のフォルダにする
        req = {"repo": "org/m", "out": os.path.join(self.tmp.name, name), "base": self.base}
        req.update(extra)
        return req

    def _texts(self, root):
        # 処理：フォルダの中の全ファイルの本文を読み、(パス, バイト列) の一覧を返す
        found = []
        for dirpath, _dirs, names in os.walk(root):
            for n in names:
                path = os.path.join(dirpath, n)
                with open(path, "rb") as f:
                    found.append((path, f.read()))
        return found

    def test_request_token_is_used_and_not_saved(self):
        # (a) 要求の token で取得でき、出力フォルダ・環境変数・manifest に token が残らないこと
        req = self._req("a", token=TOKEN)
        res = model_fetch.model_fetch_op(req)
        self.assertEqual(res["files"], len(FILES))
        self.assertIn(f"Bearer {TOKEN}", self.server.seen_auth)
        for path, body in self._texts(req["out"]):
            self.assertNotIn(TOKEN.encode(), body, path)
            self.assertNotIn(TOKEN, path)
        for k, v in os.environ.items():
            self.assertNotIn(TOKEN, v, k)
        # 応答（戻り値）にも token が無いこと
        self.assertNotIn(TOKEN, repr(res))

    def test_request_token_takes_precedence_over_env(self):
        # (a') 要求に token があれば、HF_TOKEN より優先されること（HF_TOKEN の値は使われない）
        os.environ["HF_TOKEN"] = "hf_env_other_0000"
        res = model_fetch.model_fetch_op(self._req("a2", token=TOKEN))
        self.assertEqual(res["files"], len(FILES))
        self.assertEqual(self.server.seen_auth[0], f"Bearer {TOKEN}")
        self.assertNotIn("Bearer hf_env_other_0000", self.server.seen_auth)

    def test_env_token_is_used_when_request_has_no_token(self):
        # (b) 要求に token が無い時は、HF_TOKEN が使われること（既定の挙動）
        os.environ["HF_TOKEN"] = TOKEN
        res = model_fetch.model_fetch_op(self._req("b"))
        self.assertEqual(res["files"], len(FILES))
        self.assertIn(f"Bearer {TOKEN}", self.server.seen_auth)

    def test_non_string_token_is_refused(self):
        # (c) token が文字列でない時は入力エラーにし、要求を送らないこと
        for bad in (123, ["x"], {"t": TOKEN}, True):
            with self.assertRaises(ValueError) as cm:
                model_fetch.model_fetch_op(self._req("c", token=bad))
            self.assertNotIn(TOKEN, str(cm.exception))
        self.assertEqual(self.server.seen_auth, [])

    def test_error_message_does_not_contain_request_token(self):
        # (d) 失敗時のエラー文に要求の token が含まれないこと（認証の失敗と、取得の 500 の両方）
        with self.assertRaises(ValueError) as cm:
            model_fetch.model_fetch_op(self._req("d1", token="hf_wrong_0000"))
        self.assertNotIn(TOKEN, str(cm.exception))

        self.server.mode = "fail"
        with mock.patch.object(model_fetch, "RETRY_WAIT", 0.0):
            with self.assertRaises(ValueError) as cm:
                model_fetch.model_fetch_op(self._req("d2", token=TOKEN))
        self.assertNotIn(TOKEN, str(cm.exception))


if __name__ == "__main__":
    unittest.main()
