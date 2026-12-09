# 説明文の配信の試験（U151・U163）。字ごとに返した説明文が img2txt_generate と一致し、誤りの要求が 400、ループバック以外が拒否されることを確かめる。
# {"責務":{"ServeCaptionTest":"説明文の配信が生成と一致し、誤りを 400 で拒否することを確かめる"},
#  "処理":["小さな img2txt の成果物を学習する","配信を一時ポートで起動し、説明文を受け取る","img2txt_generate と比べる","誤りの要求と外部のホストを拒否する"],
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
import img2txt  # noqa: E402
import serve_caption  # noqa: E402
from test_img2txt import image  # noqa: E402


class ServeCaptionTest(unittest.TestCase):
    # {"責務":{"ServeCaptionTest":"説明文の配信の一致と拒否"},"処理":["成果物を学習する","配信の説明文を生成と比べる"],"引数":[],"戻り値":[],"副作用":{}}

    def test_caption_matches_generate_and_bad_requests_are_400(self):
        with tempfile.TemporaryDirectory() as root:
            data = Path(root) / "data.json"
            data.write_text(json.dumps([{"pixels": image(0), "text": "dark"},
                                        {"pixels": image(255), "text": "light"}]), encoding="utf-8")
            model = str(Path(root) / "m")
            img2txt.img2txt_train({"dataset": str(data), "out_dir": model, "d_model": 16, "steps": 5, "seed": 0})
            srv = serve_caption.start_caption(model, "127.0.0.1", 0)
            threading.Thread(target=srv.serve_forever, daemon=True).start()
            try:
                url = f"http://127.0.0.1:{srv.server_address[1]}/caption"
                body = {"pixels": image(0), "max_new_tokens": 6}
                req = urllib.request.Request(url, data=json.dumps(body).encode("utf-8"),
                                             headers={"Content-Type": "application/json"}, method="POST")
                with urllib.request.urlopen(req, timeout=120) as resp:
                    lines = [json.loads(x) for x in resp.read().decode("utf-8").splitlines()]
                self.assertTrue(lines[-1].get("done"))
                want = img2txt.img2txt_generate({"model_dir": model, "pixels": image(0), "max_new_tokens": 6})
                # 字ごとに返すので、text の行をつなげたものが生成の結果と一致する（行は 1 つ以上）
                pieces = [x["text"] for x in lines if "text" in x]
                self.assertTrue(pieces)
                self.assertEqual("".join(pieces), want["text"])
                bad = {"pixels": image(0), "max_new_tokens": 0}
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
            serve_caption.start_caption("/nonexistent", "0.0.0.0", 0)


if __name__ == "__main__":
    unittest.main()
