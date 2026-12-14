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


# U2603: openai_compat の境界値・不正入力の試験（空・型違い・上限）。偽サーバーを使い、関数の仕様は変えない。
# {"責務":{"OpenAICompatBoundaryTest":"openai_compat_check と openai_compat_generate の境界値・不正入力を確かめる"},
#  "処理":["cases の空・型違い・件数の上限（50 件は通り、51 件は拒否）を確かめる","case の型違い・空の prompt・expect の型違いを拒否する","失敗の一覧は先頭 20 件で止まることを確かめる","stream の型違いを拒否する"],
#  "引数":{},"戻り値":"なし","副作用":{"通信":"ループバックの偽サーバーのみ"}}
class OpenAICompatBoundaryTest(unittest.TestCase):
    # {"責務":{"setUp":"偽のチャットサーバーを起動する"},"引数":{},"戻り値":"なし","副作用":{"通信":"ループバックのみ"}}
    def setUp(self):
        self.srv = HTTPServer(("127.0.0.1", 0), _Chat)
        threading.Thread(target=self.srv.serve_forever, daemon=True).start()
        self.base = f"http://127.0.0.1:{self.srv.server_address[1]}"

    # {"責務":{"tearDown":"偽サーバーを止める"},"引数":{},"戻り値":"なし","副作用":{"通信":"なし"}}
    def tearDown(self):
        self.srv.shutdown()
        self.srv.server_close()

    # {"責務":{"_req":"偽サーバー向けの要求を作る"},"引数":{"cases":"件数の配列"},"戻り値":{"req":"要求の辞書"},"副作用":{"通信":"なし"}}
    def _req(self, cases, **extra):
        req = {"base_url": self.base, "model": "m", "cases": cases}
        req.update(extra)
        return req

    # {"責務":{"test_case_count_boundary":"50 件は通り、51 件は上限超えで拒否する"},"引数":{},"戻り値":"なし","副作用":{"通信":"ループバック"}}
    def test_case_count_boundary(self):
        ok = [{"prompt": "yes", "expect": "yes"}] * openai_compat.MAX_CASES
        res = openai_compat.openai_compat_check(self._req(ok))
        self.assertEqual((res["passed"], res["total"]), (openai_compat.MAX_CASES, openai_compat.MAX_CASES))
        over = [{"prompt": "yes", "expect": "yes"}] * (openai_compat.MAX_CASES + 1)
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_check(self._req(over))

    # {"責務":{"test_cases_must_be_nonempty_list":"cases が空・無い・配列でない時は拒否する"},"引数":{},"戻り値":"なし","副作用":{"通信":"なし"}}
    def test_cases_must_be_nonempty_list(self):
        for bad in (None, [], "yes", {"prompt": "yes", "expect": "yes"}, 1):
            with self.assertRaises(ValueError):
                openai_compat.openai_compat_check(self._req(bad))

    # {"責務":{"test_case_shape_is_refused":"case の型違い・空の prompt・expect の欠落や型違いを拒否する"},"引数":{},"戻り値":"なし","副作用":{"通信":"なし"}}
    def test_case_shape_is_refused(self):
        bad_cases = (
            ["yes"],
            [{"expect": "yes"}],
            [{"prompt": "", "expect": "yes"}],
            [{"prompt": 3, "expect": "yes"}],
            [{"prompt": "yes"}],
            [{"prompt": "yes", "expect": 1}],
            [{"prompt": "yes", "expect": None}],
        )
        for cases in bad_cases:
            with self.assertRaises(ValueError):
                openai_compat.openai_compat_check(self._req(cases))

    # {"責務":{"test_failed_list_is_capped_at_20":"不一致が 25 件でも failed は先頭 20 件で止まり、件数は 25 のまま"},"引数":{},"戻り値":"なし","副作用":{"通信":"ループバック"}}
    def test_failed_list_is_capped_at_20(self):
        cases = [{"prompt": "no", "expect": "yes"}] * 25
        res = openai_compat.openai_compat_check(self._req(cases))
        self.assertEqual(res["passed"], 0)
        self.assertEqual(res["total"], 25)
        self.assertEqual(res["failed"], list(range(openai_compat.MAX_FAILED)))

    # {"責務":{"test_label_rules":"空の label は model に戻り、型違いの label は拒否し、label も model も無ければ拒否する"},"引数":{},"戻り値":"なし","副作用":{"通信":"ループバック"}}
    def test_label_rules(self):
        cases = [{"prompt": "yes", "expect": "yes"}]
        res = openai_compat.openai_compat_eval(self._req(cases, label=""))
        self.assertEqual(res["label"], "m")
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_eval(self._req(cases, label=3))
        with self.assertRaises(ValueError):
            openai_compat.openai_compat_eval({"base_url": self.base, "cases": cases})

    # {"責務":{"test_stream_must_be_bool":"stream が真偽値でない時（文字列・数・null）は拒否する"},"引数":{},"戻り値":"なし","副作用":{"通信":"なし"}}
    def test_stream_must_be_bool(self):
        for bad in ("yes", 1, 0, None):
            with self.assertRaises(ValueError):
                openai_compat.openai_compat_generate({"base_url": self.base, "model": "m",
                                                      "prompt": "yes", "stream": bad})


if __name__ == "__main__":
    unittest.main()
