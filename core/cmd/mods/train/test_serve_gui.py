# 内製チャット画面の配信の試験（U390）。GET / と GET /static/<file> を、ループバックの一時サーバーで確かめる。
# {"責務":{"test_serve_gui":"画面の配信が gui/chat の中だけを正しい Content-Type で返すことを確かめる"},
#  "処理":["N-gram のパッケージを一時に作り build_server で起こす","GET / と /static/style.css を確かめる","../ を含むパスと存在しないファイルが 404 になることを確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに成果物を書き、ループバックのポートを開く"}
import http.client
import os
import tempfile
import threading
import unittest

import ngram
import package
import serve_main


class ServeGuiTest(unittest.TestCase):
    # {"責務":{"ServeGuiTest":"画面の配信の試験"},"処理":["クラスで一度だけサーバーを起こす"],"引数":{},"戻り値":{},"副作用":{}}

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
        cls.srv = serve_main.build_server("package", pkg, "127.0.0.1", 0, token="t" * 16)
        cls.port = cls.srv.server_address[1]
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()
        cls.tmp.cleanup()

    def get(self, path):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request("GET", path)  # 認証ヘッダなしで取る（画面の配信に認証は要らない）
            resp = conn.getresponse()
            return resp.status, resp.getheader("Content-Type"), resp.read()
        finally:
            conn.close()

    def test_root_returns_html(self):
        status, ctype, body = self.get("/")
        self.assertEqual(status, 200)
        self.assertTrue(ctype.startswith("text/html"))
        self.assertIn("<form", body.decode("utf-8"))

    def test_static_css_and_js(self):
        status, ctype, body = self.get("/static/style.css")
        self.assertEqual((status, ctype.split(";")[0]), (200, "text/css"))
        self.assertTrue(body)
        status, ctype, _ = self.get("/static/app.js")
        self.assertEqual((status, ctype.split(";")[0]), (200, "text/javascript"))

    def test_path_escape_is_404(self):
        for path in ["/static/../index.html", "/static/..%2f..%2fserve_main.py", "/static/../../../../README.md",
                     "/static/%2e%2e/x", "/static/sub/style.css"]:
            self.assertEqual(self.get(path)[0], 404, path)

    def test_missing_file_is_404(self):
        self.assertEqual(self.get("/static/none.css")[0], 404)
        self.assertEqual(self.get("/other")[0], 404)

    def test_post_still_needs_token(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        conn.request("POST", "/package", body=b"{}", headers={"Content-Type": "application/json"})
        self.assertEqual(conn.getresponse().status, 401)
        conn.close()

    def test_learn_screen_is_served(self):
        # 学習画面（U397）は /learn/ と /learn/static/<file>。gui/learn の外へは出さない
        status, ctype, body = self.get("/learn/")
        self.assertEqual((status, ctype.split(";")[0]), (200, "text/html"))
        self.assertIn("train-start", body.decode("utf-8"))
        self.assertEqual(self.get("/learn/static/app.js")[0], 200)
        for path in ["/learn/static/../index.html", "/learn/static/sub/x.js", "/learn/static/none.js"]:
            self.assertEqual(self.get(path)[0], 404, path)

    def test_agent_screen_is_served(self):
        # エージェント画面（U730）は /agent と /agent/ と /agent/static/<file>。gui/agent の外へは出さない
        for path in ["/agent", "/agent/", "/agent?x=1"]:
            status, ctype, body = self.get(path)
            self.assertEqual((status, ctype), (200, "text/html; charset=utf-8"), path)
            self.assertIn("agent-form", body.decode("utf-8"))
        for path, ctype in [("/agent/static/app.js", "text/javascript"), ("/agent/static/style.css", "text/css")]:
            status, got, body = self.get(path)
            self.assertEqual((status, got.split(";")[0]), (200, ctype), path)
            self.assertTrue(body)
        for path in ["/agent/static/../index.html", "/agent/static/sub/x.js", "/agent/static/none.js", "/agent/static/.x", "/agentx"]:
            self.assertEqual(self.get(path)[0], 404, path)
        # 既存の画面は変わらない
        self.assertIn("<form", self.get("/")[2].decode("utf-8"))

    def post(self, path, body, token=None):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        headers = {"Content-Type": "application/json"}
        if token:
            headers["Authorization"] = "Bearer " + token
        try:
            conn.request("POST", path, body=body, headers=headers)
            return conn.getresponse().status
        finally:
            conn.close()

    def test_ops_entry_is_guarded(self):
        # /ops/<名前> は認証が要り、許可リスト外は 404、不正な本文は 400、入力の誤りは 400
        self.assertEqual(self.post("/ops/train", b"{}"), 401)
        tok = "t" * 16
        self.assertEqual(self.post("/ops/export", b"{}", tok), 404)
        self.assertEqual(self.post("/ops/train", b"[1]", tok), 400)
        self.assertEqual(self.post("/ops/train", b"{}", tok), 400)  # dataset 等が無い


if __name__ == "__main__":
    unittest.main()
