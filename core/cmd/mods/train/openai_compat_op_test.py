# openai_compat_generate op の試験（U141）。偽のループバックサーバーで本文が返り、接続先の誤りは ValueError になることを確かめる。
# {"責務":{"test_openai_compat_op":"op が本文を返し、接続先の誤りを拒否することを確かめる"},
#  "処理":["偽のループバックサーバーを一時ポートで起動する","op を呼んで本文を確かめる","外部の接続先と欠けた prompt を拒否する"],
#  "引数":{},"戻り値":"なし（失敗時は unittest の失敗）","副作用":"ループバックの一時ポートで通信する"}
import json
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import openai_compat  # noqa: E402


class Fake(BaseHTTPRequestHandler):
    # {"責務":{"Fake":"chat/completions に固定の本文を返す偽のサーバー"},"処理":["POST を読み捨て、固定の応答を返す"],"引数":{},"戻り値":{},"副作用":{}}
    def do_POST(self):
        self.rfile.read(int(self.headers.get("Content-Length", 0)))
        body = json.dumps({"choices": [{"message": {"content": "pong"}}]}).encode("utf-8")
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(body)))
        self.end_headers()
        self.wfile.write(body)

    def log_message(self, *args):
        pass


class OpenAICompatOpTest(unittest.TestCase):
    # {"責務":{"OpenAICompatOpTest":"op の本文と拒否"},"処理":["偽のサーバーで本文を確かめる","誤りの接続先を拒否する"],"引数":{},"戻り値":{},"副作用":{}}

    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_returns_reply_text(self):
        out = openai_compat.openai_compat_generate({"base_url": self.base, "model": "m", "prompt": "ping"})
        self.assertEqual(out, {"text": "pong", "tokens_requested": 64})

    def test_external_host_is_refused(self):
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_generate({"base_url": "http://example.com", "model": "m", "prompt": "x"})

    def test_missing_prompt_is_refused(self):
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_generate({"base_url": self.base, "model": "m"})


class OpenAICompatCheckTest(unittest.TestCase):
    # openai_compat_check の一致と不一致の数え方を、偽のサーバー（固定の本文 pong）で確かめる

    @classmethod
    def setUpClass(cls):
        cls.srv = HTTPServer(("127.0.0.1", 0), Fake)
        threading.Thread(target=cls.srv.serve_forever, daemon=True).start()
        cls.base = f"http://127.0.0.1:{cls.srv.server_address[1]}"

    @classmethod
    def tearDownClass(cls):
        cls.srv.shutdown()
        cls.srv.server_close()

    def test_counts_exact_matches(self):
        out = openai_compat.openai_compat_check({"base_url": self.base, "model": "m", "cases": [
            {"prompt": "a", "expect": "pong"}, {"prompt": "b", "expect": "ping"}, {"prompt": "c", "expect": "pong"}]})
        self.assertEqual(out, {"passed": 2, "total": 3, "failed": [1]})

    def test_bad_cases_are_refused(self):
        bad = [None, [], [{"prompt": "", "expect": "x"}], [{"prompt": "a"}], [{"prompt": "a", "expect": 1}]]
        for cases in bad:
            with self.subTest(cases=cases):
                with self.assertRaises(ValueError):
                    openai_compat.openai_compat_check({"base_url": self.base, "model": "m", "cases": cases})

    def test_too_many_cases_are_refused(self):
        cases = [{"prompt": "a", "expect": "pong"}] * 51
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_check({"base_url": self.base, "model": "m", "cases": cases})


    def test_failed_list_is_capped(self):
        # 不一致が 25 件でも failed は先頭 20 件だけ返し、件数は total と passed で数える
        cases = [{"prompt": "a", "expect": "x"}] * 25
        out = openai_compat.openai_compat_check({"base_url": self.base, "model": "m", "cases": cases})
        self.assertEqual(out["passed"], 0)
        self.assertEqual(out["total"], 25)
        self.assertEqual(out["failed"], list(range(20)))

    def test_bad_max_tokens_is_refused(self):
        # max_tokens は 1〜4096 の整数だけ。bool と範囲外は INVALID_INPUT（ValueError）
        for mt in [0, 4097, True, "8"]:
            with self.subTest(max_tokens=mt):
                with self.assertRaises(ValueError):
                    openai_compat.openai_compat_generate({"base_url": self.base, "model": "m",
                                                          "prompt": "x", "max_tokens": mt})

    def test_bad_seed_is_refused(self):
        # seed は整数だけ。文字列と bool は、送信前に ValueError になる
        for seed in ["1", True, 1.5]:
            with self.subTest(seed=seed):
                with self.assertRaises(ValueError):
                    openai_compat.openai_compat_check({"base_url": self.base, "model": "m", "seed": seed,
                                                       "cases": [{"prompt": "a", "expect": "pong"}]})


if __name__ == "__main__":
    unittest.main()
