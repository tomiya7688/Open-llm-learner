# 配信の共通の堅牢化の試験（U152）。生成の枠が使用中なら 429 になり、解放後は通ること、要求の大きさの境界を確かめる。
# {"責務":{"ServeCommonTest":"同時処理の枠と要求の大きさの境界を確かめる"},
#  "処理":["枠を別の要求が使っている状態を作り、配信が 429 を返すことを確かめる","枠を返した後は要求が通ることを確かめる","Content-Length の境界を確かめる"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く","通信":"ループバックのみ"}}
import json
import os
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import ngram  # noqa: E402
import serve  # noqa: E402
import serve_common  # noqa: E402


class ServeCommonTest(unittest.TestCase):
    # {"責務":{"ServeCommonTest":"枠と大きさの試験"},"処理":["小さな N-gram の成果物で配信を起動する","枠の占有と解放で応答を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.dir = tempfile.TemporaryDirectory()
        data = os.path.join(cls.dir.name, "d.txt")
        with open(data, "w", encoding="utf-8") as f:
            f.write("abcabc\n")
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

    def post(self):
        body = json.dumps({"model_dir": self.model, "prompt": "a", "max_new_tokens": 2, "seed": 0}).encode("utf-8")
        req = urllib.request.Request(self.url, data=body, headers={"Content-Type": "application/json"}, method="POST")
        return urllib.request.urlopen(req, timeout=30)

    def test_busy_slot_returns_429_then_recovers(self):
        self.assertTrue(serve_common._GEN_LOCK.acquire(blocking=False))
        try:
            with self.assertRaises(urllib.error.HTTPError) as cm:
                self.post()
            self.assertEqual(cm.exception.code, 429)
        finally:
            serve_common._GEN_LOCK.release()
        with self.post() as resp:
            self.assertTrue(json.loads(resp.read().decode("utf-8").splitlines()[-1]).get("done"))

    def test_length_bounds(self):
        self.assertEqual(serve_common.length_ok("1"), (True, 1))
        self.assertEqual(serve_common.length_ok(str(serve_common.MAX_BODY)), (True, serve_common.MAX_BODY))
        for bad in ["0", str(serve_common.MAX_BODY + 1), "-3", "abc", None]:
            with self.subTest(bad=bad):
                self.assertFalse(serve_common.length_ok(bad)[0])


if __name__ == "__main__":
    unittest.main()
