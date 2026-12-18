# チャットの画像の生成（txt2img）の経路の試験（W2）。画面（gui/chat）が送る要求の形を、実サーバーで確かめる。
# {"責務":{"module":"チャット画面で文を送ると画像が返る経路（GET / の画面に生成の入力、capabilities で画像生成が使えると分かる、image_generate の POST /package、返った PGM が画面の pgmCanvas で読める形）を、build_server で起こした実サーバーで確かめる"},
#  "処理":["会話モデルと txt2img の成果物を一時に作り、画像生成つきのパッケージを build_server で起こす","画面の配信（GET /）に画像生成のボタンと gui/chat の app.js の読込みがあることを確かめる","capabilities で image_generate を得て、画面と同じ形の image_generate を送る","応答が 200 で、指示文（prompt）と PGM（pgm）を持ち、PGM の大きさと画素数が画面の読込みの条件を満たすことを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに成果物を書き、ループバックのポートを開く"}
import http.client
import json
import os
import tempfile
import threading
import unittest

import ngram
import package
import serve_main
import txt2img


# {"責務":{"_post":"POST /package を送り、状態コードと JSON の応答を返す（チャット画面の post と同じ送り方）"},
#  "引数":{"port":"ポート","body":"要求の辞書"},"戻り値":"(状態コード, 応答の辞書)"}
def _post(port, body):
    conn = http.client.HTTPConnection("127.0.0.1", port, timeout=120)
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


# {"責務":{"_pgm_fits_screen":"画面の pgmCanvas と同じ条件（P2、256 以下の大きさ、画素数の足りること）で PGM を読めるかを返す"},
#  "引数":{"pgm":"PGM の文字列"},"戻り値":"(読めるか, 幅, 高さ)"}
def _pgm_fits_screen(pgm):
    t = str(pgm).split()
    if len(t) < 4 or t[0] != "P2":
        return False, 0, 0
    w, h, mx = int(t[1]), int(t[2]), int(t[3])
    if not (0 < w <= 256 and 0 < h <= 256 and mx > 0):
        return False, w, h
    return len(t) >= 4 + w * h, w, h


class ChatTxt2ImgPathTest(unittest.TestCase):
    # {"責務":{"ChatTxt2ImgPathTest":"チャットの画像生成の経路の試験"},"処理":["クラスで一度だけ、画像生成つきのパッケージのサーバーを起こす"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.tmp = tempfile.TemporaryDirectory()
        root = cls.tmp.name
        # 会話モデル（N-gram）と画像生成（txt2img）を小さく作る
        corpus = os.path.join(root, "corpus.txt")
        with open(corpus, "w", encoding="utf-8") as f:
            f.write("the team scored a goal\nthe player won the match\nadd salt to the hot pan\n")
        conv = os.path.join(root, "conv")
        ngram.ngram_train({"dataset": corpus, "out_dir": conv, "order": 3, "k": 0.1})
        t2i = os.path.join(root, "t2i.json")
        with open(t2i, "w", encoding="utf-8") as f:
            json.dump([{"text": "sun", "pixels": [[250, 250], [250, 250]]},
                       {"text": "night", "pixels": [[5, 5], [5, 5]]}] * 4, f)
        img_gen = os.path.join(root, "img_gen")
        txt2img.txt2img_train({"dataset": t2i, "out_dir": img_gen, "steps": 20, "d_model": 16,
                               "n_layer": 1, "n_head": 2})
        pkg = os.path.join(root, "pkg")
        package.package_build({"out_dir": pkg, "roles": {"conversation": conv, "image_gen": img_gen}})
        # 画面の配信と同じ口（build_server）で起こす
        cls.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def test_page_has_generate_button_and_script(self):
        # 画面に画像生成のボタンと、チャットの app.js の読込みがある
        status, html = _get(self.port, "/")
        self.assertEqual(status, 200)
        self.assertIn('id="image-gen"', html)
        self.assertIn("/static/app.js", html)
        status, js = _get(self.port, "/static/app.js")
        self.assertEqual(status, 200)
        self.assertIn('"image_generate"', js)
        self.assertIn("showGenerated", js)

    def test_chat_generate_returns_pgm_for_screen(self):
        # 画面が capabilities で画像生成の機能を得て、文を送ると指示文と画面で読める PGM が返る
        status, caps = _post(self.port, {"kind": "capabilities"})
        self.assertEqual(status, 200)
        self.assertTrue(caps["image_generate"])
        # 画面の genBtn と同じ要求の形（kind と text）
        status, doc = _post(self.port, {"kind": "image_generate", "text": "a bright sun"})
        self.assertEqual(status, 200)
        self.assertEqual(doc["kind"], "image_generate")
        self.assertIsInstance(doc["prompt"], str)
        self.assertNotIn("out_path", doc)
        ok, w, h = _pgm_fits_screen(doc["pgm"])
        self.assertTrue(ok, f"画面で読めない PGM です（{w}x{h}）")


if __name__ == "__main__":
    unittest.main()
