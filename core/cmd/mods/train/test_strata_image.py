# Strata の画像入力（strata_image）の試験（U205）。偽のループバックサーバーで、要求の形・形式の検査・応答の読取りを確かめる。
# {"責務":{"module":"画像の形式と枚数の検査、image_url の要求の形、応答の読取り、入力の誤り"}}
import base64
import json
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import strata_image

PNG = b"\x89PNG\r\n\x1a\n" + b"\x00" * 8


class _Strata(BaseHTTPRequestHandler):
    # {"責務":{"do_POST":"要求を記録し、本文 reply を chat の応答の形で返す"}}
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        self.server.seen.append(json.loads(self.rfile.read(n) or b"{}"))
        data = json.dumps({"choices": [{"message": {"role": "assistant", "content": self.server.reply}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *args):
        pass


class StrataImageTest(unittest.TestCase):
    # {"責務":{"setUp":"偽の Strata を起動する"}}
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), _Strata)
        self.srv.seen = []
        self.srv.reply = "赤い丸があります"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"

    # {"責務":{"tearDown":"偽サーバーを止める"}}
    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def test_sends_image_url_part_and_reads_text(self):
        img = base64.b64encode(PNG).decode()
        res = strata_image.strata_image_describe({"base_url": self.base, "prompt": "何が写っていますか",
                                                  "images": [img]})
        self.assertEqual(res, {"text": "赤い丸があります"})
        body = self.srv.seen[0]
        self.assertEqual(body["model"], "strata")
        parts = body["messages"][0]["content"]
        self.assertEqual(parts[0], {"type": "text", "text": "何が写っていますか"})
        self.assertEqual(parts[1]["type"], "image_url")
        self.assertEqual(parts[1]["image_url"]["url"], f"data:image/png;base64,{img}")

    def test_rejects_unknown_format_and_bad_base64(self):
        with self.assertRaises(ValueError):
            strata_image.build_message("x", [base64.b64encode(b"BMxxxx").decode()])
        with self.assertRaises(ValueError):
            strata_image.build_message("x", ["!!!"])

    def test_count_and_prompt_are_limited(self):
        img = base64.b64encode(PNG).decode()
        with self.assertRaises(ValueError):
            strata_image.build_message("x", [])
        with self.assertRaises(ValueError):
            strata_image.build_message("x", [img] * 5)
        with self.assertRaises(ValueError):
            strata_image.build_message("", [img])

    def test_total_size_is_limited(self):
        big = base64.b64encode(b"\x89PNG\r\n\x1a\n" + b"\x00" * (9 * 1024 * 1024)).decode()
        with self.assertRaises(ValueError):
            strata_image.build_message("x", [big, big])

    def test_non_loopback_is_refused(self):
        img = base64.b64encode(PNG).decode()
        with self.assertRaises(ValueError):
            strata_image.strata_image_describe({"base_url": "http://example.com", "prompt": "x", "images": [img]})

    def test_bad_reply_shape_is_reported(self):
        self.srv.reply = None
        img = base64.b64encode(PNG).decode()
        with self.assertRaises(ValueError):
            strata_image.strata_image_describe({"base_url": self.base, "prompt": "x", "images": [img]})


if __name__ == "__main__":
    unittest.main()


class StrataImageBoundaryTest(unittest.TestCase):
    # {"責務":{"setUp":"偽の Strata を起動する（境界の試験用）"}}
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), _Strata)
        self.srv.seen = []
        self.srv.reply = "境界"
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"

    # {"責務":{"tearDown":"偽サーバーを止める"}}
    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    # {"責務":{"test_maximum_count_is_accepted":"上限の 4 枚はそのまま通り、5 枚は拒否される（U250）"}}
    def test_maximum_count_is_accepted(self):
        img = base64.b64encode(PNG).decode()
        msg = strata_image.build_message("x", [img] * strata_image.MAX_IMAGES)
        self.assertEqual(len(msg["content"]) - 1, strata_image.MAX_IMAGES)
        with self.assertRaises(ValueError):
            strata_image.build_message("x", [img] * (strata_image.MAX_IMAGES + 1))

    # {"責務":{"test_max_tokens_bounds_are_enforced":"max_tokens の 1 と 512 は通り、0 と 513 は拒否される（U250）"}}
    def test_max_tokens_bounds_are_enforced(self):
        img = base64.b64encode(PNG).decode()
        for ok in (1, 512):
            r = strata_image.strata_image_describe({"base_url": self.base, "prompt": "x",
                                                    "images": [img], "max_tokens": ok})
            self.assertEqual(r["text"], "境界")
        for bad in (0, 513):
            with self.assertRaises(ValueError):
                strata_image.strata_image_describe({"base_url": self.base, "prompt": "x",
                                                    "images": [img], "max_tokens": bad})
