# 外部の画像生成 Runtime（openai_image.py）の試験。偽のループバックサーバーで、要求の形・応答の検査・保存を確かめる。
# {"責務":{"module":"要求本文の検査、応答の PNG 検査、接続・応答誤りの扱い、op の保存"}}
import base64
import json
import os
import tempfile
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import openai_client
import openai_image

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 16


class _Fake(BaseHTTPRequestHandler):
    # {"責務":{"do_POST":"受けた要求を記録し、設定された応答を返す"}}
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        self.server.seen.append((self.path, json.loads(self.rfile.read(n) or b"{}")))
        status, body = self.server.reply
        data = body if isinstance(body, bytes) else json.dumps(body).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class OpenAIImageTest(unittest.TestCase):
    # {"責務":{"setUp":"偽サーバーを起動する"}}
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), _Fake)
        self.srv.seen = []
        self.srv.reply = (200, {"data": [{"b64_json": base64.b64encode(PNG).decode()}]})
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"

    # {"責務":{"tearDown":"偽サーバーを止める"}}
    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def test_request_shape_and_saved_png(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "a.png")
            res = openai_image.openai_image_generate(
                {"base_url": self.base, "prompt": "赤い丸", "width": 128, "height": 64, "out_path": out})
            path, body = self.srv.seen[0]
            self.assertEqual(path, "/v1/images/generations")
            self.assertEqual(body["prompt"], "赤い丸")
            self.assertEqual(body["size"], "128x64")
            self.assertEqual(body["response_format"], "b64_json")
            with open(out, "rb") as f:
                self.assertEqual(f.read(), PNG)
            self.assertEqual(res["bytes"], len(PNG))

    def test_non_png_reply_is_rejected(self):
        self.srv.reply = (200, {"data": [{"b64_json": base64.b64encode(b"GIF89a").decode()}]})
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                openai_image.openai_image_generate(
                    {"base_url": self.base, "prompt": "x", "out_path": os.path.join(d, "a.png")})
            self.assertFalse(os.path.exists(os.path.join(d, "a.png")))

    def test_server_error_is_reported(self):
        self.srv.reply = (500, {"error": "x"})
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                openai_image.openai_image_generate(
                    {"base_url": self.base, "prompt": "x", "out_path": os.path.join(d, "a.png")})

    def test_non_loopback_url_is_refused(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                openai_image.openai_image_generate(
                    {"base_url": "http://example.com", "prompt": "x", "out_path": os.path.join(d, "a.png")})

    def test_unreachable_server_is_reported(self):
        with tempfile.TemporaryDirectory() as d:
            with self.assertRaises(ValueError):
                openai_image.openai_image_generate(
                    {"base_url": "http://127.0.0.1:1", "prompt": "x", "timeout": 2,
                     "out_path": os.path.join(d, "a.png")})

    def test_bad_request_values_are_refused(self):
        with tempfile.TemporaryDirectory() as d:
            out = os.path.join(d, "a.png")
            bad = [
                {"base_url": self.base, "prompt": "", "out_path": out},
                {"base_url": self.base, "prompt": "x" * 1001, "out_path": out},
                {"base_url": self.base, "prompt": "x", "width": 10, "out_path": out},
                {"base_url": self.base, "prompt": "x", "height": True, "out_path": out},
                {"base_url": self.base, "prompt": "x", "out_path": os.path.join(d, "no", "a.png")},
                {"base_url": self.base, "prompt": "x", "out_path": out, "timeout": 0},
            ]
            for req in bad:
                with self.subTest(req=req):
                    with self.assertRaises(ValueError):
                        openai_image.openai_image_generate(req)
            self.assertEqual(self.srv.seen, [])

    def test_parse_reply_detects_broken_shape(self):
        with self.assertRaises(openai_client.RuntimeFault):
            openai_image.parse_image_reply({"data": []})


if __name__ == "__main__":
    unittest.main()
