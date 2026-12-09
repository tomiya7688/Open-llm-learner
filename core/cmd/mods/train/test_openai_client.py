"""OpenAI 互換の通信部分の試験。ループバックの偽サーバーで、成功・誤りの応答・接続先の拒否を確かめる。"""
import json
import socket
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import openai_client as client


class Fake(BaseHTTPRequestHandler):
    reply = {"choices": [{"message": {"content": "hello"}}]}
    status = 200

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        body = json.dumps(self.reply).encode("utf-8")
        self.send_response(self.status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


def serve(handler):
    srv = HTTPServer(("127.0.0.1", 0), handler)
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


class TestChatClient(unittest.TestCase):
    def setUp(self):
        Fake.reply = {"choices": [{"message": {"content": "hello"}}]}
        Fake.status = 200
        self.srv, self.url = serve(Fake)

    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def test_reply_text_is_returned(self):
        self.assertEqual(client.ChatClient(self.url).chat("m", "hi"), "hello")

    def test_missing_choices_is_a_fault(self):
        Fake.reply = {"nope": 1}
        with self.assertRaises(client.RuntimeFault):
            client.ChatClient(self.url).chat("m", "hi")

    def test_non_string_content_is_a_fault(self):
        Fake.reply = {"choices": [{"message": {"content": 3}}]}
        with self.assertRaises(client.RuntimeFault):
            client.ChatClient(self.url).chat("m", "hi")

    def test_http_error_is_a_fault(self):
        Fake.status = 500
        with self.assertRaises(client.RuntimeFault):
            client.ChatClient(self.url).chat("m", "hi")

    def test_refused_connection_is_unavailable(self):
        s = socket.socket()
        s.bind(("127.0.0.1", 0))
        port = s.getsockname()[1]
        s.close()
        with self.assertRaises(client.RuntimeUnavailable):
            client.ChatClient(f"http://127.0.0.1:{port}").chat("m", "hi")


class TestRequestChecks(unittest.TestCase):
    def test_only_loopback_http_is_allowed(self):
        for bad in ["https://127.0.0.1:1", "http://example.com", "", None, "ftp://127.0.0.1"]:
            with self.subTest(bad=bad):
                with self.assertRaises(ValueError):
                    client.check_base_url(bad)

    def test_trailing_slash_is_removed(self):
        self.assertEqual(client.check_base_url("http://localhost:8000/"), "http://localhost:8000")

    def test_build_body_rejects_bad_values(self):
        cases = [("", "x", 1, 0), ("m", "", 1, 0), ("m", "x", 0, 0), ("m", "x", 5000, 0),
                 ("m", "x", True, 0), ("m", "x", 1, "7")]
        for model, prompt, mt, seed in cases:
            with self.subTest(case=(model, prompt, mt, seed)):
                with self.assertRaises(ValueError):
                    client.build_body(model, prompt, mt, seed)

    def test_build_body_is_deterministic(self):
        body = client.build_body("m", "hi", 8, 3)
        self.assertEqual(body["temperature"], 0)
        self.assertFalse(body["stream"])
        self.assertEqual(body["seed"], 3)


if __name__ == "__main__":
    unittest.main()


class SlowFake(BaseHTTPRequestHandler):
    # {"責務":{"do_POST":"応答を遅らせ、接続先の時間切れを起こす（U249）"}}
    def do_POST(self):
        import time
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        time.sleep(1.5)
        try:
            self.send_response(200)
            self.end_headers()
        except OSError:
            pass

    def log_message(self, *args):
        pass


class RawFake(BaseHTTPRequestHandler):
    # {"責務":{"do_POST":"既定の本文（RawFake.body）をそのまま返す（U249）"}}
    body = b"not json"

    def do_POST(self):
        length = int(self.headers.get("Content-Length", 0))
        self.rfile.read(length)
        self.send_response(200)
        self.send_header("Content-Length", str(len(self.body)))
        self.end_headers()
        self.wfile.write(self.body)

    def log_message(self, *args):
        pass


class TestChatClientEdgeCases(unittest.TestCase):
    # {"責務":{"test_slow_server_times_out_as_unavailable":"時間切れは接続できないとして RuntimeUnavailable で止まる（U249）"}}
    def test_slow_server_times_out_as_unavailable(self):
        srv, url = serve(SlowFake)
        try:
            c = client.ChatClient(url, timeout=0.2)
            with self.assertRaises(client.RuntimeUnavailable):
                c.chat("m", "hi")
        finally:
            srv.server_close()

    # {"責務":{"test_non_json_body_is_a_fault":"JSON でない応答は RuntimeFault で止まる（U249）"}}
    def test_non_json_body_is_a_fault(self):
        RawFake.body = b"not json"
        srv, url = serve(RawFake)
        try:
            with self.assertRaises(client.RuntimeFault):
                client.ChatClient(url).chat("m", "hi")
        finally:
            srv.shutdown()
            srv.server_close()

    # {"責務":{"test_empty_choices_is_a_fault":"choices が空の応答は RuntimeFault で止まる（U249）"}}
    def test_empty_choices_is_a_fault(self):
        RawFake.body = json.dumps({"choices": []}).encode("utf-8")
        srv, url = serve(RawFake)
        try:
            with self.assertRaises(client.RuntimeFault):
                client.ChatClient(url).chat("m", "hi")
        finally:
            srv.shutdown()
            srv.server_close()
