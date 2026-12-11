# 資源の表示（U401）の試験。GET /resources と、POST /package の速さの項目を、ループバックで確かめる。
import http.client
import json
import os
import tempfile
import threading
import unittest
from unittest import mock

import hardware
import ngram
import package
import serve_main

TOKEN = "t" * 16


class ServeResourcesTest(unittest.TestCase):
    # {"責務":{"ServeResourcesTest":"資源の表示の試験"},"処理":["クラスで一度だけサーバーを起こす"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        data = os.path.join(cls.tmp.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
        model = os.path.join(cls.tmp.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": model, "order": 3})
        pkg = os.path.join(cls.tmp.name, "pkg")
        os.makedirs(pkg)
        package.package_build({"out_dir": pkg, "roles": {"conversation": model}})
        cls.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0, token=TOKEN)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def request(self, method, path, body=None, headers=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request(method, path, body=body, headers=headers or {})
            resp = conn.getresponse()
            return resp.status, json.loads(resp.read().decode("utf-8"))
        finally:
            conn.close()

    def test_resources_returns_json_with_keys(self):
        status, doc = self.request("GET", "/resources")  # 認証なしで取れる
        self.assertEqual(status, 200)
        for key in ("ram_free_bytes", "vram_free_bytes", "cores", "alternatives"):
            self.assertIn(key, doc)
        self.assertIsInstance(doc["alternatives"], list)

    def test_resources_null_when_unavailable(self):
        with mock.patch.object(hardware, "detect", return_value={"ram_bytes": None, "cores": None, "vram_bytes": 0}):
            status, doc = self.request("GET", "/resources")
        self.assertEqual(status, 200)
        self.assertIsNone(doc["ram_free_bytes"])
        self.assertIsNone(doc["vram_free_bytes"])

    def test_resources_null_when_detect_fails(self):
        with mock.patch.object(hardware, "detect", side_effect=RuntimeError("x")):
            status, doc = self.request("GET", "/resources")
        self.assertEqual(status, 200)
        self.assertIsNone(doc["ram_free_bytes"])

    def test_resources_lists_small_alternatives_when_low(self):
        low = {"ram_bytes": 64 * 2**20, "cores": 2, "vram_bytes": 0}
        with mock.patch.object(hardware, "detect", return_value=low):
            status, doc = self.request("GET", "/resources")
        self.assertEqual(status, 200)
        for alt in doc["alternatives"]:
            self.assertIn("id", alt)

    def test_package_text_has_tokens_per_second(self):
        body = json.dumps({"kind": "text", "text": "ab", "max_new_tokens": 8}).encode("utf-8")
        status, doc = self.request("POST", "/package", body, {"Authorization": "Bearer " + TOKEN, "Content-Type": "application/json"})
        self.assertEqual(status, 200)
        self.assertIn("text", doc)  # 既存のキーは残る
        self.assertIn("tokens_per_second", doc)
        self.assertIsInstance(doc["tokens_per_second"], (int, float))
        self.assertGreaterEqual(doc["elapsed_seconds"], 0)

    def test_post_still_needs_token(self):
        body = json.dumps({"kind": "text", "text": "ab"}).encode("utf-8")
        status, _ = self.request("POST", "/package", body, {"Content-Type": "application/json"})
        self.assertEqual(status, 401)


if __name__ == "__main__":
    unittest.main()
