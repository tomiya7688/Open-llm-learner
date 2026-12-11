# 外部向け配信の設定と認証の試験（U346）。127.0.0.1 の一時ポートだけを使い、実際の外部へは出さない。
# {"責務":{"test_serve_remote_auth":"バインド先の検査と Bearer トークンの認証を確かめる"},
#  "処理":["既定がループバックであること","allow_remote・トークン長の検査","正しい・違う・無いトークンの応答"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに成果物を書き、一時ポートで待ち受ける"}
import contextlib
import io
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from unittest import mock

import ngram
import serve_main

TOKEN = "0123456789abcdef-secret"


class ServeRemoteAuthTest(unittest.TestCase):
    # {"責務":{"ServeRemoteAuthTest":"serve_main の外部配信設定と認証の試験"},"処理":["成果物を一度作る","各設定で build_server を呼ぶ"],"引数":{},"戻り値":{},"副作用":{}}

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

    # {"責務":{"_serve":"サーバーを別スレッドで起動し、URL を返す"},"引数":{"srv":"HTTPServer"},"戻り値":{"url":"POST 先"},"副作用":{"スレッド":"終了時に止める"}}
    def _serve(self, srv):
        t = threading.Thread(target=srv.serve_forever, daemon=True)
        t.start()
        self.addCleanup(t.join, 5)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        return f"http://127.0.0.1:{srv.server_address[1]}/generate"

    # {"責務":{"_post":"POST して (状態, 本文) を返す"},"引数":{"url":"宛先","auth":"Authorization の値か None"},"戻り値":{"res":"状態と本文"}}
    def _post(self, url, auth=None):
        body = json.dumps({"model_dir": self.model, "prompt": "ab", "max_new_tokens": 3}).encode()
        req = urllib.request.Request(url, data=body, method="POST", headers={"Content-Type": "application/json"})
        if auth:
            req.add_header("Authorization", auth)
        try:
            with urllib.request.urlopen(req, timeout=10) as r:
                return r.status, r.read()
        except urllib.error.HTTPError as e:
            return e.code, e.read()

    def test_default_is_loopback(self):
        srv = serve_main.build_server("ngram", self.model)
        self.addCleanup(srv.server_close)
        self.assertEqual(srv.server_address[0], "127.0.0.1")

    def test_remote_without_allow_remote_is_refused(self):
        with self.assertRaises(ValueError):
            serve_main.build_server("ngram", self.model, "0.0.0.0", 0, False, TOKEN)

    def test_remote_without_token_is_refused(self):
        with self.assertRaises(ValueError):
            serve_main.build_server("ngram", self.model, "0.0.0.0", 0, True, None)

    def test_short_token_is_refused(self):
        with self.assertRaises(ValueError):
            serve_main.build_server("ngram", self.model, "0.0.0.0", 0, True, "short")
        with self.assertRaises(ValueError):
            serve_main.build_server("ngram", self.model, "127.0.0.1", 0, False, "short")

    def test_correct_token_passes(self):
        url = self._serve(serve_main.build_server("ngram", self.model, "127.0.0.1", 0, False, TOKEN))
        status, _ = self._post(url, "Bearer " + TOKEN)
        self.assertEqual(status, 200)

    def test_wrong_or_missing_token_is_401(self):
        url = self._serve(serve_main.build_server("ngram", self.model, "127.0.0.1", 0, False, TOKEN))
        self.assertEqual(self._post(url, "Bearer " + TOKEN[:-1] + "x")[0], 401)
        self.assertEqual(self._post(url, None)[0], 401)
        self.assertEqual(self._post(url, "Basic " + TOKEN)[0], 401)

    def test_no_token_keeps_old_behavior(self):
        url = self._serve(serve_main.build_server("ngram", self.model))
        self.assertEqual(self._post(url)[0], 200)

    def test_main_refuses_remote_host_from_env(self):
        env = {serve_main.HOST_ENV: "0.0.0.0"}
        err = io.StringIO()
        with mock.patch.dict(os.environ, env), contextlib.redirect_stderr(err):
            self.assertEqual(serve_main.main(["--kind", "ngram", "--model-dir", self.model]), 2)
        self.assertNotIn(TOKEN, err.getvalue())


if __name__ == "__main__":
    unittest.main()
