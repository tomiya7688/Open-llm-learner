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


if __name__ == "__main__":
    unittest.main()
