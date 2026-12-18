# チャットの画像の説明（img2txt）の経路の試験（W1）。画面（gui/chat）が送る要求の形を、実サーバーで確かめる。
# {"責務":{"module":"チャット画面で画像を送ると説明文が返る経路（GET / の画面、capabilities で画像説明が使えると分かる、image_describe の POST /package）を、build_server で起こした実サーバーで確かめる"},
#  "処理":["img2txt と会話モデルの成果物を一時に作り、画像説明つきのパッケージを build_server で起こす","画面の配信（GET /）に画像の入力欄と image_attach.js の読込みがあることを確かめる","capabilities で image_describe と image_size を得て、画面と同じ一辺の画素を image_describe で送る","応答が 200 で text（説明文）を持つことを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに成果物を書き、ループバックのポートを開く"}
import http.client
import json
import os
import tempfile
import threading
import unittest

import img2txt
import ngram
import package
import serve_main


# {"責務":{"_post":"POST /package を送り、状態コードと JSON の応答を返す（チャット画面の post と同じ送り方）"},
#  "引数":{"port":"ポート","body":"要求の辞書"},"戻り値":"(状態コード, 応答の辞書)"}
def _post(port, body):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=60)
    try:
        conn.request("POST", "/package", body=json.dumps(body).encode("utf-8"),
                     headers={"Content-Type": "application/json"})
        resp = conn.getresponse()
        return resp.status, json.loads(resp.read())
    finally:
        conn.close()


# {"責務":{"_get":"GET のパスを取り、状態コードと本文（UTF-8）を返す"},
#  "引数":{"port":"ポート","path":"パス"},"戻り値":"(状態コード, 本文の文字列)"}
def _get(port, path):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=30)
    try:
        conn.request("GET", path)
        resp = conn.getresponse()
        return resp.status, resp.read().decode("utf-8", errors="replace")
    finally:
        conn.close()


class ChatImg2TxtPathTest(unittest.TestCase):
    # {"責務":{"ChatImg2TxtPathTest":"チャットの画像の説明の経路の試験"},"処理":["クラスで一度だけ、画像説明つきのパッケージのサーバーを起こす"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        # 会話モデル（N-gram）と画像説明（img2txt）を小さく作る
        corpus = os.path.join(root, "corpus.txt")
        with open(corpus, "w", encoding="utf-8") as f:
            f.write("the team scored a goal\nthe player won the match\n")
        conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": corpus, "out_dir": conv, "order": 3, "k": 0.1})
        cap = os.path.join(root, "cap.json")
        with open(cap, "w", encoding="utf-8") as f:
            json.dump([{"pixels": [[0] * 8] * 8, "text": "dark"}, {"pixels": [[255] * 8] * 8, "text": "light"}], f)
        desc = os.path.join(root, "desc")
        img2txt.img2txt_train({"dataset": cap, "out_dir": desc, "d_model": 16, "steps": 1, "seed": 0})
        pkg = os.path.join(root, "pkg")
        package.package_build({"out_dir": pkg, "roles": {"conversation": conv, "image_describe": desc}})
        # 画面の配信と同じ口（build_server）で起こす
        cls.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def test_page_has_image_input_and_script(self):
        # 画面に画像の入力欄と、添付の検査の読込みがある
        status, html = _get(self.port, "/")
        self.assertEqual(status, 200)
        self.assertIn('id="image-file"', html)
        self.assertIn("/static/image_attach.js", html)
        status, js = _get(self.port, "/static/image_attach.js")
        self.assertEqual(status, 200)

    def test_chat_image_send_returns_description(self):
        # 画面が capabilities で画像説明の機能と一辺を得て、同じ形の画素を送ると説明文が返る
        status, caps = _post(self.port, {"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertTrue(caps["image_describe"])
        side = caps.get("image_size", 32)
        channels = caps.get("image_channels", 1)
        self.assertEqual(channels, 1)
        # 画面の imagePixels と同じ形（一辺の二次元配列・濃淡）
        pixels = [[128] * side for _ in range(side)]
        status, doc = _post(self.port, {"kind": "image_describe", "pixels": pixels})
        self.assertEqual(status, 200)
        self.assertEqual(doc["kind"], "image_describe")
        self.assertIsInstance(doc["text"], str)


if __name__ == "__main__":
    unittest.main()
