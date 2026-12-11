# 外部ランタイムの比較（openai_compat_eval と evaltable.build_match_table）の試験（U199）。偽サーバーで完全一致を数える。
# {"責務":{"module":"完全一致の数え方、比較表の並べ替え、入力の誤り"}}
import json
import threading
import unittest
from http.server import HTTPServer

import evaltable
import openai_compat
from test_openai_image import _Fake


class _Chat(_Fake):
    # {"責務":{"do_POST":"prompt が yes と言えば yes と返す、それ以外は no と返す（偽のチャット応答）"}}
    def do_POST(self):
        n = int(self.headers.get("Content-Length", 0))
        body = json.loads(self.rfile.read(n) or b"{}")
        text = "yes" if "yes" in body["messages"][-1]["content"] else "no"
        data = json.dumps({"choices": [{"message": {"role": "assistant", "content": text}}]}).encode()
        self.send_response(200)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)


class OpenAICompatEvalTest(unittest.TestCase):
    # {"責務":{"setUp":"偽のチャットサーバーを起動する"}}
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), _Chat)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"

    # {"責務":{"tearDown":"偽サーバーを止める"}}
    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def test_counts_exact_matches(self):
        cases = [{"prompt": "yes please", "expect": "yes"}, {"prompt": "no", "expect": "yes"},
                 {"prompt": "yes", "expect": "yes"}]
        res = openai_compat.openai_compat_eval({"base_url": self.base, "model": "m", "cases": cases})
        self.assertEqual(res, {"label": "m", "kind": "external", "passed": 2, "total": 3})

    def test_label_overrides_model(self):
        cases = [{"prompt": "yes", "expect": "yes"}]
        res = openai_compat.openai_compat_eval({"base_url": self.base, "model": "m", "cases": cases, "label": "x"})
        self.assertEqual(res["label"], "x")

    def test_bad_input_is_refused(self):
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_eval({"base_url": self.base, "model": "m", "cases": []})
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_eval({"base_url": "http://example.com", "model": "m",
                                              "cases": [{"prompt": "a", "expect": "b"}]})

    def test_match_table_sorts_by_rate(self):
        rows = [{"label": "b", "passed": 1, "total": 2}, {"label": "a", "passed": 2, "total": 2},
                {"label": "c", "passed": 1, "total": 2}]
        t = evaltable.build_match_table(rows)
        self.assertEqual([r["label"] for r in t["rows"]], ["a", "b", "c"])
        self.assertEqual(t["best"], "a")
        self.assertEqual(t["rows"][0]["exact_match"], 1.0)

    def test_match_table_rejects_bad_rows(self):
        with self.assertRaises(ValueError):
            evaltable.build_match_table([])
        with self.assertRaises(ValueError):
            evaltable.build_match_table([{"label": "x", "passed": 3, "total": 2}])
        with self.assertRaises(ValueError):
            evaltable.build_match_table([{"label": "x", "passed": 0, "total": 0}])


class EvaltableOpenAIEvalTest(unittest.TestCase):
    # {"責務":{"setUp":"偽のチャットサーバー（yes を含む文に yes、他に no）を起動する"}}
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), _Chat)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"

    # {"責務":{"tearDown":"偽サーバーを止める"}}
    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    def test_match_is_recorded(self):
        row = evaltable.openai_compat_eval(self.base, "m", "yes please", "yes")
        self.assertTrue(row["match"])
        self.assertEqual((row["passed"], row["total"], row["got"], row["label"]), (1, 1, "yes", "m"))

    def test_mismatch_is_recorded(self):
        row = evaltable.openai_compat_eval(self.base, "m", "hello", "yes", label="x")
        self.assertFalse(row["match"])
        self.assertEqual((row["passed"], row["got"], row["label"]), (0, "no", "x"))
        # 評価表にそのまま載せられる
        self.assertEqual(evaltable.build_match_table([row])["rows"][0]["exact_match"], 0.0)

    def test_non_loopback_is_refused(self):
        for url in ("http://example.com", "https://127.0.0.1:1", "http://192.168.0.1:8000"):
            with self.assertRaises(ValueError):
                evaltable.openai_compat_eval(url, "m", "yes", "yes")

    def test_bad_expect_is_refused(self):
        with self.assertRaises(ValueError):
            evaltable.openai_compat_eval(self.base, "m", "yes", None)


if __name__ == "__main__":
    unittest.main()
