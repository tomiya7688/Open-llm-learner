# OpenAI 互換ランタイムの評価表の行（benchtable.openai_bench_row・U485）の試験。偽のサーバー（ループバックの一時ポート）だけを使う。
# {"責務":{"module":"損失と再現率が行になること、接続失敗で表が壊れないこと、入力の誤りを確かめる"}}
import json
import socket
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer

import benchtable


class FakeChat(BaseHTTPRequestHandler):
    # {"責務":{"FakeChat":"prompt に応じた本文を返す偽の chat。flaky が真なら呼ぶたびに違う本文を返す"}}
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n))
        self.server.count += 1
        prompt = body["messages"][-1]["content"]
        text = f"{prompt}!" if not self.server.flaky else f"{prompt}{self.server.count}"
        data = json.dumps({"choices": [{"message": {"content": text}, "finish_reason": "stop"}]}).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def log_message(self, *a):
        pass


def start(flaky=False):
    # {"責務":{"start":"偽サーバーを起動し、(サーバー, base_url) を返す"}}
    srv = HTTPServer(("127.0.0.1", 0), FakeChat)
    srv.count, srv.flaky = 0, flaky
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    return srv, f"http://127.0.0.1:{srv.server_address[1]}"


def closed_port():
    # {"責務":{"closed_port":"誰も待ち受けていないループバックの接続先を返す"}}
    s = socket.socket()
    s.bind(("127.0.0.1", 0))
    port = s.getsockname()[1]
    s.close()
    return f"http://127.0.0.1:{port}"


class OpenAIBenchRowTest(unittest.TestCase):
    def test_loss_and_reproducibility_become_row(self):
        srv, base = start()
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        row = benchtable.openai_bench_row({"base_url": base, "model": "m", "prompts": ["a", "b"],
                                           "expected": ["a!", "x"]})
        self.assertTrue(row["measured"])
        self.assertEqual(row["runtime"], "openai_compat")
        self.assertEqual(row["label"], "m")
        self.assertEqual(row["reproducible_rate"], 1.0)
        self.assertEqual(row["expected_match_rate"], 0.5)
        self.assertEqual(row["loss"], 0.5)
        self.assertIsInstance(row["seconds"], float)
        self.assertEqual(row["cases"], 2)

    def test_nonreproducible_lowers_rate(self):
        srv, base = start(flaky=True)
        self.addCleanup(srv.server_close)
        self.addCleanup(srv.shutdown)
        row = benchtable.openai_bench_row({"base_url": base, "model": "m", "prompts": ["a"]})
        self.assertEqual(row["reproducible_rate"], 0.0)
        self.assertIsNone(row["loss"])
        self.assertIsNone(row["expected_match_rate"])

    def test_connection_failure_gives_unmeasured_row(self):
        row = benchtable.openai_bench_row({"base_url": closed_port(), "model": "m", "prompts": ["a"],
                                           "expected": ["a!"]})
        self.assertFalse(row["measured"])
        self.assertIsNone(row["loss"])
        self.assertIsNone(row["reproducible_rate"])
        self.assertIsNone(row["seconds"])
        self.assertTrue(row["error"])

    def test_bad_input_is_refused(self):
        for req in ({"base_url": "http://127.0.0.1:1", "model": "m", "prompts": []},
                    {"base_url": "http://127.0.0.1:1", "model": "m", "prompts": ["a"], "expected": []},
                    {"base_url": "http://127.0.0.1:1", "prompts": ["a"]}):
            with self.assertRaises(ValueError):
                benchtable.openai_bench_row(req)


if __name__ == "__main__":
    unittest.main()
