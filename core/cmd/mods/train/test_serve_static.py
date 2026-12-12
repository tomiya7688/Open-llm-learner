# 配信経由の GUI 検査の試験（U733）。/static/ の応答（Content-Type・404・パスの除外・ヘッダ）を、ループバックの一時サーバーで確かめる。
# {"責務":{"test_serve_static":"/static/ の配信が gui/chat の直下の通常ファイルだけを、正しい型とヘッダで返すことを確かめる"},
#  "処理":["N-gram のパッケージを一時に作り build_server で起こす","拡張子ごとの Content-Type と本文の長さを確かめる","存在しない・..・区切り・隠し・NUL・符号化されたパスが 404 になることを確かめる","キャッシュ関連のヘッダの現状を確かめる"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"一時フォルダに成果物を書き、ループバックのポートを開く"}
import http.client
import json
import os
import socket
import tempfile
import threading
import unittest

import ngram
import package
import serve_main


class ServeStaticTest(unittest.TestCase):
    # {"責務":{"ServeStaticTest":"/static/ の配信の試験"},"処理":["クラスで一度だけサーバーを起こす"],"引数":{},"戻り値":{},"副作用":{}}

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

    # {"責務":{"fetch":"認証なしで GET し、応答の状態・ヘッダ・本文を返す"},"引数":{"path":"要求のパス"},"戻り値":{"r":"(状態, ヘッダの辞書（小文字の名前）, 本文)"}}
    def fetch(self, path):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request("GET", path)
            resp = conn.getresponse()
            return resp.status, {k.lower(): v for k, v in resp.getheaders()}, resp.read()
        finally:
            conn.close()

    # {"責務":{"raw_get":"パスを正規化せず、生の要求行のまま GET し、状態の数を返す（NUL・制御文字の確認用）"},"引数":{"target":"要求行のパス（bytes）"},"戻り値":{"status":"状態の数"}}
    def raw_get(self, target):
        with socket.create_connection(("127.0.0.1", self.port), timeout=30) as s:
            s.sendall(b"GET " + target + b" HTTP/1.1\r\nHost: x\r\nConnection: close\r\n\r\n")
            data = b""
            while True:
                chunk = s.recv(65536)
                if not chunk:
                    break
                data += chunk
        return int(data.split(b" ", 2)[1])

    def test_content_types(self):
        expected = {"/static/style.css": "text/css", "/static/app.js": "text/javascript", "/static/markdown.js": "text/javascript", "/": "text/html"}
        for path, ctype in expected.items():
            status, headers, body = self.fetch(path)
            self.assertEqual(status, 200, path)
            self.assertEqual(headers["content-type"].split(";")[0], ctype, path)
            self.assertTrue(body, path)

    def test_body_matches_file_and_length(self):
        status, headers, body = self.fetch("/static/app.js")
        with open(os.path.join(serve_main.GUI_DIR, "app.js"), "rb") as f:
            self.assertEqual(body, f.read())
        self.assertEqual(int(headers["content-length"]), len(body))

    def test_query_and_fragment_are_ignored(self):
        self.assertEqual(self.fetch("/static/app.js?v=1")[0], 200)
        self.assertEqual(self.fetch("/static/style.css#x")[0], 200)

    def test_missing_is_404_json(self):
        status, headers, body = self.fetch("/static/none.css")
        self.assertEqual(status, 404)
        self.assertEqual(headers["content-type"], "application/json; charset=utf-8")
        self.assertIn("error", json.loads(body.decode("utf-8")))
        for path in ["/static/", "/static", "/static//", "/nothing", "/staticx/app.js"]:
            self.assertEqual(self.fetch(path)[0], 404, path)

    def test_path_traversal_is_rejected(self):
        for path in ["/static/..", "/static/../index.html", "/static/../../../../etc/passwd", "/static/..%2f..%2fserve_main.py",
                     "/static/%2e%2e/index.html", "/static/%2e%2e%2fserve_main.py", "/static/..\\index.html",
                     "/static/sub/../app.js", "/static/./app.js", "/static//app.js", "/static/.hidden", "/static/%00app.js",
                     "/learn/static/../../chat/index.html", "/agent/static/../../chat/index.html"]:
            status, _, body = self.fetch(path)
            self.assertEqual(status, 404, path)
            self.assertNotIn(b"<form", body, path)

    def test_nul_and_control_characters_are_rejected(self):
        for target in [b"/static/app.js\x00.css", b"/static/\x00", b"/static/..\x00/index.html"]:
            self.assertIn(self.raw_get(target), (400, 404), target)

    def test_symlink_escape_is_not_served(self):
        # 画面のフォルダの外を指すシンボリックリンクは、gui_file が実パスで確かめて拒否する
        outside = os.path.join(self.tmp.name, "secret.txt")
        with open(outside, "w", encoding="utf-8") as f:
            f.write("secret")
        gui = os.path.join(self.tmp.name, "gui")
        os.makedirs(gui)
        with open(os.path.join(gui, "ok.txt"), "w", encoding="utf-8") as f:
            f.write("ok")
        try:
            os.symlink(outside, os.path.join(gui, "link.txt"))
        except (OSError, NotImplementedError):
            self.skipTest("シンボリックリンクを作れない環境")
        self.assertTrue(serve_main.gui_file("/static/ok.txt", gui_dir=gui))
        self.assertIsNone(serve_main.gui_file("/static/link.txt", gui_dir=gui))

    def test_response_headers(self):
        # 現状の配り方: nosniff を付け、認証・Cookie は使わず、長期のキャッシュの指示は出さない
        for path in ["/static/app.js", "/static/style.css", "/", "/static/none.css"]:
            _, headers, _ = self.fetch(path)
            self.assertEqual(headers.get("x-content-type-options"), "nosniff", path)
            self.assertNotIn("set-cookie", headers, path)
            self.assertNotIn("www-authenticate", headers, path)
            cache = headers.get("cache-control", "")
            self.assertNotIn("immutable", cache, path)
            self.assertNotRegex(cache, r"max-age=(?!0)\d+", path)

    def test_post_to_static_is_not_served(self):
        conn = http.client.HTTPConnection("127.0.0.1", self.port, timeout=30)
        try:
            conn.request("POST", "/static/app.js", body=b"{}", headers={"Content-Type": "application/json"})
            self.assertEqual(conn.getresponse().status, 401)  # 認証なしの POST は従来どおり拒否
        finally:
            conn.close()


if __name__ == "__main__":
    unittest.main()
