# 配信の試験。ループバックの一時ポートで、一字ずつの NDJSON・同じ seed の一致・要求の誤りの 400 を確かめる。
# {"責務":{"test_serve":"純正 Runtime の配信が、生成の列と同じ字を段階的に返し、誤りを 400 で拒否することを確かめる"},
#  "処理":["N-gram の成果物を作る","サーバーを一時ポートで起動する","要求を送り、NDJSON の行と done を確かめる","誤りの要求と範囲外のホストを拒否する"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに成果物を書き、ループバックで通信する"}
import json
import os
import tempfile
import threading
import unittest
import urllib.error
import urllib.request

import ngram
import serve


class TestServe(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        data = os.path.join(cls.dir.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabcabcabc\n")
        cls.model = os.path.join(cls.dir.name, "m")
        ngram.ngram_train({"dataset": data, "out_dir": cls.model, "order": 3})
        cls.srv = serve.start(cls.model, "127.0.0.1", 0)
        cls.url = f"http://127.0.0.1:{cls.srv.server_address[1]}/generate"
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.dir.cleanup()

    def post(self, body, path=None):
        url = self.url if path is None else self.url.replace("/generate", path)
        req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                     headers={"Content-Type": "application/json"}, method="POST")
        return urllib.request.urlopen(req, timeout=30)

    def test_streams_the_same_bytes_as_generate(self):
        body = {"model_dir": self.model, "prompt": "ab", "max_new_tokens": 6, "seed": 4}
        lines = [json.loads(x) for x in self.post(body).read().decode("utf-8").splitlines()]
        got = [x["byte"] for x in lines if "byte" in x]
        self.assertEqual([x["i"] for x in lines if "byte" in x], list(range(6)))
        self.assertEqual(lines[-1], {"done": True, "tokens": 6, "stopped": False})
        table, order, k = ngram.ngram_load(self.model)
        self.assertEqual(got, ngram.generate(table, b"ab", order, k, 6, 4))

    def test_bad_requests_are_400(self):
        bad = [
            {"model_dir": self.model, "prompt": "a", "max_new_tokens": 0},
            {"model_dir": self.model, "prompt": "a", "max_new_tokens": 5000},
            {"model_dir": self.model, "prompt": 3, "max_new_tokens": 2},
            {"model_dir": self.model, "prompt": "a", "max_new_tokens": 2, "seed": True},
            {"prompt": "a", "max_new_tokens": 2},
        ]
        for body in bad:
            with self.subTest(body=body):
                with self.assertRaises(urllib.error.HTTPError) as cm:
                    self.post(body)
                self.assertEqual(cm.exception.code, 400)

    def test_other_paths_are_404(self):
        with self.assertRaises(urllib.error.HTTPError) as cm:
            self.post({}, path="/other")
        self.assertEqual(cm.exception.code, 404)

    def test_non_loopback_host_is_refused(self):
        with self.assertRaises(ValueError):
            serve.start(self.model, "0.0.0.0", 0)


if __name__ == "__main__":
    unittest.main()
