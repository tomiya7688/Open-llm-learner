# 神経の成果物の配信の試験（U140）。字の差分を連結すると、学習MODの生成の続きと一致し、誤りの要求は 400 になることを確かめる。
# {"責務":{"ServeNeuralTest":"神経の配信が生成の続きと一致し、誤りを 400 で拒否することを確かめる"},
#  "処理":["gru の小さな成果物を学習し manifest を書く","ループバックの一時ポートで配信を起動する","要求を送り、差分を連結して trainer.generate と比べる","誤りの要求を 400 で拒否する"],
#  "引数":[],"戻り値":[],"副作用":{"ファイル":"一時フォルダに成果物を書く","通信":"ループバックのみ"}}
import json
import sys
import tempfile
import threading
import unittest
import urllib.error
import urllib.request
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import serve_neural  # noqa: E402
import trainer  # noqa: E402


class ServeNeuralTest(unittest.TestCase):
    # {"責務":{"ServeNeuralTest":"神経の配信の一致と拒否"},"処理":["成果物を学習する","配信の応答を確かめる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_stream_matches_generate_continuation(self):
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            corpus = root / "corpus.txt"
            corpus.write_text("the quick brown fox jumps over the lazy dog. " * 40, encoding="utf-8")
            model_dir = root / "gru"
            trainer.train({"dataset": str(corpus), "out_dir": str(model_dir), "arch": "gru",
                           "d_model": 16, "n_layer": 1, "context": 16, "batch_size": 4,
                           "steps": 2, "device": "cpu"})
            trainer.export_manifest({"model_dir": str(model_dir), "out_path": str(model_dir / "manifest.json")})
            srv = serve_neural.start_neural(str(model_dir), "127.0.0.1", 0)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{srv.server_address[1]}/generate"
                body = {"prompt": "the ", "max_new_tokens": 8, "temperature": 0.0, "seed": 1}
                req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                             headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=120) as resp:
                    lines = [json.loads(x) for x in resp.read().decode("utf-8").splitlines()]
                self.assertTrue(lines[-1].get("done"))
                text = "".join(x["text"] for x in lines if "text" in x)
                want = trainer.generate({"model_dir": str(model_dir), "prompt": "the ", "max_new_tokens": 8,
                                         "temperature": 0.0, "seed": 1, "device": "cpu"})["continuation"]
                self.assertEqual(text, want)
                bad = dict(body, max_new_tokens=0)
                req = urllib.request.Request(url, data=json.dumps(bad).encode("utf-8"),
                                             headers={"Content-Type": "application/json"}, method="POST")
                with self.assertRaises(urllib.error.HTTPError) as cm:
                    urllib.request.urlopen(req, timeout=120)
                self.assertEqual(cm.exception.code, 400)
            finally:
                srv.shutdown()
                srv.server_close()

    def test_non_loopback_is_refused(self):
        with self.assertRaises(ValueError):
            serve_neural.start_neural("/nonexistent", "0.0.0.0", 0)


if __name__ == "__main__":
    unittest.main()
