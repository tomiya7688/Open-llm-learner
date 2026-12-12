# 学習画面の試し打ち（U562）の試験。POST /ops/package_run を、ループバックで確かめる。
import http.client
import json
import os
import tempfile
import threading
import unittest

import ngram
import package
import serve_main

TOKEN = "t" * 16


class LearnTrialTest(unittest.TestCase):
    # {"責務":{"LearnTrialTest":"試し打ちの入口（許可・上限・日本語の拒否）の試験"},"処理":["クラスで一度だけサーバーを起こす"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        cls.pkg = os.path.join(cls.tmp.name, "pkg")
        os.makedirs(cls.pkg)
        package.package_build({"out_dir": cls.pkg, "roles": {"conversation": model}})
        cls.srv = serve_main.build_server("package", cls.pkg, "127.0.0.1", 0, token=TOKEN)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    # {"責務":{"post":"/ops/package_run へ JSON を送り、状態と応答の辞書を返す"},"引数":{"req":"要求の辞書"},"戻り値":"(状態, 辞書)","副作用":{"通信":"ループバックへ送る"}}
    def post(self, req):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request("POST", "/ops/package_run", body=json.dumps(req).encode("utf-8"),
                         headers={"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8"))
        finally:
            conn.close()

    def test_package_run_is_allowed_and_returns_text(self):
        self.assertIn("package_run", serve_main.LEARN_OPS)
        status, doc = self.post({"package_dir": self.pkg, "kind": "text", "text": "ab", "max_new_tokens": 8})
        self.assertEqual(status, 200)
        self.assertIsInstance(doc["result"]["text"], str)

    def test_too_many_tokens_is_rejected_in_japanese(self):
        status, doc = self.post({"package_dir": self.pkg, "text": "ab", "max_new_tokens": serve_main.TRIAL_MAX_TOKENS + 1})
        self.assertEqual(status, 400)
        self.assertIn("上限", doc["error"])

    def test_boundary_tokens_is_accepted(self):
        status, _ = self.post({"package_dir": self.pkg, "text": "ab", "max_new_tokens": serve_main.TRIAL_MAX_TOKENS})
        self.assertEqual(status, 200)

    def test_long_text_is_rejected_in_japanese(self):
        status, doc = self.post({"package_dir": self.pkg, "text": "あ" * (serve_main.TRIAL_MAX_CHARS + 1), "max_new_tokens": 4})
        self.assertEqual(status, 400)
        self.assertIn("長すぎ", doc["error"])

    def test_bad_values_are_rejected(self):
        for req, word in (({"text": "ab", "max_new_tokens": 0}, "1 以上"),
                          ({"text": "ab", "max_new_tokens": True}, "1 以上"),
                          ({"text": "ab", "max_new_tokens": "8"}, "1 以上"),
                          ({"text": "  "}, "入力する文"),
                          ({"text": 3}, "入力する文")):
            status, doc = self.post(dict(req, package_dir=self.pkg))
            self.assertEqual(status, 400, req)
            self.assertIn(word, doc["error"])

    def test_image_kinds_are_not_allowed(self):
        status, doc = self.post({"package_dir": self.pkg, "kind": "image_generate", "text": "ab", "out_path": "/tmp/x.png"})
        self.assertEqual(status, 400)
        self.assertIn("文章", doc["error"])

    def test_trial_limit_error_accepts_defaults(self):
        self.assertIsNone(serve_main.trial_limit_error({"text": "ab"}))

    def test_audit_name_is_kept(self):
        self.assertEqual(serve_main.audit_op_name("/ops/package_run"), "/ops/package_run")


if __name__ == "__main__":
    unittest.main()
