# 画像生成の配信の試験（U150）。画素の行が txt2img_generate と一致し、誤りの要求が 400 になり、ループバック以外が拒否されることを確かめる。
# {"責務":{"ServeImageTest":"画像生成の配信が生成の画素と一致し、誤りを 400 で拒否することを確かめる"},
#  "処理":["小さな txt2img の成果物を学習する","配信を一時ポートで起動し、行の NDJSON を集める","txt2img_generate と画素を比べる","誤りの要求と外部のホストを拒否する"],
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
import serve_image  # noqa: E402
import txt2img  # noqa: E402
from test_txt2img import _rows  # noqa: E402


class ServeImageTest(unittest.TestCase):
    # {"責務":{"ServeImageTest":"画像生成の配信の一致と拒否"},"処理":["成果物を学習する","配信の行を txt2img_generate と比べる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_rows_match_generate_and_bad_requests_are_400(self):
        with tempfile.TemporaryDirectory() as tmp:
            data = os.path.join(tmp, "data.json")
            with open(data, "w", encoding="utf-8") as f:
                json.dump(_rows(), f)
            out = os.path.join(tmp, "model")
            txt2img.txt2img_train({"dataset": data, "out_dir": out, "steps": 40, "d_model": 16,
                                   "n_layer": 1, "n_head": 2, "lr": 0.01, "seed": 0})
            srv = serve_image.start_image(out, "127.0.0.1", 0)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{srv.server_address[1]}/image"
                body = {"prompt": "sun", "temperature": 0, "seed": 0}
                req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                             headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=120) as resp:
                    lines = [json.loads(x) for x in resp.read().decode("utf-8").splitlines()]
                self.assertTrue(lines[-1].get("done"))
                rows = [x["pixels"] for x in lines if "pixels" in x]
                want = txt2img.txt2img_generate({"model_dir": out, "prompt": "sun", "temperature": 0, "seed": 0})
                self.assertEqual(rows, want["pixels"])
                self.assertEqual((lines[0]["height"], lines[0]["width"]), (want["height"], want["width"]))
                bad = dict(body, temperature=-1)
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
            serve_image.start_image("/nonexistent", "0.0.0.0", 0)


if __name__ == "__main__":
    unittest.main()
